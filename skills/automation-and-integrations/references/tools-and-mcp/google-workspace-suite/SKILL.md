---
name: google-workspace-suite
description: Automates Gmail, Drive, Sheets, Docs, and Calendar through the Google APIs (Python google-api-python-client, Node googleapis) or Apps Script, with correct auth, minimal scopes, batching, quota-safe retries, and idempotent writes. Use when asked to "read/send Gmail from a script", "write rows to a Google Sheet", "upload or export Drive files", "fill a Docs template", "create Calendar events", "set up a service account / domain-wide delegation", or when debugging 403/429 rateLimitExceeded errors.
---

# Google Workspace Automation

## Contents
- Overview
- When to Use / NOT
- Workflow
- Auth Setup
- Service Recipes
- Quotas, Batching, Retries
- Idempotency
- Apps Script
- Checklist
- Pitfalls

## Overview
Scripted access to Workspace data through the REST APIs. The hard parts are rarely the calls themselves; they are choosing the right identity, requesting the smallest scopes, staying inside per-user and per-project quotas, and making reruns safe.

## When to Use / NOT
Use for scheduled jobs, ETL into or out of Sheets, mail triage, report generation into Docs/Drive, calendar provisioning.

Do NOT use when:
- A one-off manual edit is faster in the UI.
- The data really belongs in a database; Sheets is not a transactional store (no row locking, cell limits per spreadsheet).
- The user only needs the agent to edit a single file interactively and a Workspace connector/MCP tool is available.

## Workflow
1. **Pick the identity** (see Auth Setup): acting as one human -> OAuth user flow; unattended server job on shared resources -> service account; acting as many users in a Workspace domain -> service account + domain-wide delegation (DWD).
2. **Enable only the APIs needed** in the Cloud project (Gmail API, Drive API, Sheets API, Docs API, Calendar API).
3. **List exact scopes** per operation and pick the narrowest (table below).
4. **Write a thin client** per service with `fields=` partial responses and pagination.
5. **Wrap every call** in retry-with-backoff for 429, 5xx, and 403 rate-limit reasons.
6. **Make writes idempotent** (stable IDs, upsert by key, or a processed-ledger).
7. **Dry-run** against a test spreadsheet/folder/calendar before production IDs.

## Auth Setup

| Need | Identity | Notes |
| --- | --- | --- |
| Personal script on your own data | OAuth user (installed app) | Store refresh token in `token.json`, never commit it |
| Server writes to a sheet/folder it owns or is shared with | Service account | Share the file/folder with the SA email |
| Read/send mail or calendars of domain users | SA + DWD | Admin console -> Security -> API controls -> Domain-wide delegation; authorize the SA client ID with exact scopes |

Service accounts have no Gmail mailbox; Gmail always needs user OAuth or DWD impersonation.

Scope minimization (prefer the left column):

| Narrow | Broad (avoid unless required) |
| --- | --- |
| `gmail.readonly`, `gmail.send`, `gmail.modify` | `https://mail.google.com/` |
| `drive.file` (only files the app created/opened) | `drive`, `drive.readonly` |
| `spreadsheets.readonly` | `spreadsheets` |
| `calendar.events`, `calendar.readonly` | `calendar` |

All scopes are prefixed `https://www.googleapis.com/auth/`. Restricted scopes (full Gmail, full Drive) trigger verification for public OAuth apps.

```python
# pip install google-api-python-client google-auth google-auth-oauthlib
from google.oauth2 import service_account
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
creds = service_account.Credentials.from_service_account_file("sa.json", scopes=SCOPES)
# DWD: act as a domain user
# creds = creds.with_subject("ops@example.com")
sheets = build("sheets", "v4", credentials=creds, cache_discovery=False)
```

```python
# OAuth user flow (desktop/CLI)
import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

def user_creds(scopes):
    creds = Credentials.from_authorized_user_file("token.json", scopes) if os.path.exists("token.json") else None
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    elif not creds or not creds.valid:
        creds = InstalledAppFlow.from_client_secrets_file("client_secret.json", scopes).run_local_server(port=0)
    with open("token.json", "w") as f:
        f.write(creds.to_json())
    return creds
```

```ts
// npm i googleapis
import { google } from "googleapis";
const auth = new google.auth.GoogleAuth({ keyFile: "sa.json", scopes: ["https://www.googleapis.com/auth/spreadsheets"] });
const sheets = google.sheets({ version: "v4", auth });
```

Changing scopes invalidates stored tokens: delete `token.json` and re-consent.

## Service Recipes

**Sheets** (A1 notation; quote sheet names with spaces: `'Q3 Data'!A2:F`).
```python
sid = "SPREADSHEET_ID"
rows = sheets.spreadsheets().values().get(
    spreadsheetId=sid, range="'Q3 Data'!A2:F", valueRenderOption="UNFORMATTED_VALUE"
).execute().get("values", [])            # trailing empty cells/rows are omitted

sheets.spreadsheets().values().batchUpdate(spreadsheetId=sid, body={
    "valueInputOption": "RAW",           # RAW = literal; USER_ENTERED = parse like typing (formulas, dates)
    "data": [{"range": "Summary!B2", "values": [[42]]},
             {"range": "Summary!B3", "values": [["=SUM(Data!C:C)"]]}],
}).execute()
```
Use `values.append(..., valueInputOption=..., insertDataOption="INSERT_ROWS")` for logs. Formatting, adding sheets, and sorting go through `spreadsheets().batchUpdate(body={"requests": [...]})`. Use `USER_ENTERED` only when you want formulas/dates parsed; otherwise `RAW` prevents `=`-prefixed user input from becoming formulas.

**Drive**: `files().list(q="'FOLDER_ID' in parents and trashed=false", fields="nextPageToken, files(id,name,mimeType,modifiedTime)", pageSize=100)`; loop on `pageToken`. Add `supportsAllDrives=True, includeItemsFromAllDrives=True` for shared drives. Export native files with `files().export(fileId=..., mimeType="application/pdf")`. Upload with `MediaFileUpload` (`googleapiclient.http`) and `files().create(body=meta, media_body=media, fields="id")`. Share with `permissions().create(fileId=..., body={"type": "user", "role": "reader", "emailAddress": ...}, sendNotificationEmail=False)`.

**Gmail**: `users().messages().list(userId="me", q="is:unread label:invoices newer_than:7d")`, then `messages().get(..., format="metadata")` when headers suffice. Send by base64url-encoding an `email.message.EmailMessage` into `{"raw": ...}` for `messages().send(userId="me", body=...)`. Mark processed with `messages().modify(..., body={"addLabelIds": [LABEL_ID], "removeLabelIds": ["UNREAD"]})`.

**Docs** (templating): copy the template with Drive `files().copy`, then `documents().batchUpdate(documentId=..., body={"requests": [{"replaceAllText": {"containsText": {"text": "{{client}}", "matchCase": True}, "replaceText": "Acme"}}]})`. For index-based inserts, apply requests from the end of the document backwards so earlier indexes stay valid.

**Calendar**: `events().insert(calendarId="primary", body={...,"start": {"dateTime": "2026-12-18T10:00:00", "timeZone": "Europe/Berlin"}}, sendUpdates="none")`. Always send an explicit `timeZone`.

## Quotas, Batching, Retries
- Quotas are per project and per user per minute; read the real numbers in Cloud Console -> APIs & Services -> Quotas rather than hardcoding.
- Errors to retry: `429`, `500/502/503/504`, and `403` whose reason is `rateLimitExceeded` or `userRateLimitExceeded`. Do NOT retry other 403s (permission, `insufficientPermissions`) or 400/404.
- Backoff: `sleep(min(2**n + random.random(), 64))`, cap attempts (5-7). In Python, `request.execute(num_retries=5)` adds built-in exponential backoff for transient errors.
- Reduce call count first: one `values.batchGet`/`batchUpdate` instead of per-cell calls; `fields=` to shrink payloads.
- HTTP batch for many small independent calls (Drive, Gmail, Calendar):
```python
def cb(request_id, response, exception):
    if exception: failures.append((request_id, exception))
batch = drive.new_batch_http_request(callback=cb)
for fid in file_ids[:100]:                        # keep batches small; each inner call still counts toward quota
    batch.add(drive.files().get(fileId=fid, fields="id,name"), request_id=fid)
batch.execute()
```
Retry only the failed `request_id`s, not the whole batch.

## Idempotency
Jobs get re-run; design so a rerun does not duplicate.
- Calendar: set a client-generated event `id` (lowercase base32hex: `a-v`, `0-9`, 5-1024 chars) derived from your source key; a duplicate insert returns 409, which you treat as success.
- Drive: store your source key in `appProperties` and look it up first: `q="appProperties has { key='sourceId' and value='123' }"`.
- Sheets: upsert by key column (read keys, update existing rows by range, append only new ones), not blind `append`.
- Gmail: apply a "processed" label after handling and exclude it in the query (`-label:processed`); for sends, keep a ledger of sent keys before calling `send`.

## Apps Script
Use when logic lives next to the data and runs under the user's account without a Cloud key.
- Read/write ranges in bulk: `range.getValues()` / `range.setValues(rows)`, never per-cell loops.
- Executions are time-limited (about 6 minutes); checkpoint progress in `PropertiesService.getScriptProperties()` and resume on the next time-driven trigger (`ScriptApp.newTrigger("job").timeBased().everyHours(1).create()`).
- Guard concurrent trigger runs with `LockService.getScriptLock().tryLock(30000)`.
- Version control with `clasp` (3.x: `clasp clone-script <scriptId>`, `clasp push`; 2.x used `clasp clone`).

## Checklist
- [ ] Identity matches the job (user OAuth vs SA vs SA+DWD).
- [ ] Narrowest scopes; DWD allowlist matches code scopes exactly.
- [ ] Secrets (`sa.json`, `token.json`, `client_secret.json`) in `.gitignore`/secret store.
- [ ] Pagination loops on `nextPageToken`; `fields=` set.
- [ ] Retries limited to 429/5xx/rate-limit 403 with jittered backoff.
- [ ] Writes idempotent; rerun tested against a test file.
- [ ] Explicit `valueInputOption` and calendar `timeZone`.

## Pitfalls
- "File not found" with a service account usually means the file was never shared with the SA email.
- `403 storageQuotaExceeded` when a service account creates or uploads a file: service accounts have no Drive storage quota of their own. Create files in a shared drive the SA is a member of (with `supportsAllDrives=True`), or impersonate a user via DWD.
- DWD 401 `unauthorized_client`: scopes requested in code are not a subset of the ones authorized in the Admin console.
- `values.get` drops trailing blank cells; pad rows before indexing columns.
- Numbers and dates come back formatted as strings unless `valueRenderOption="UNFORMATTED_VALUE"`.
- Shared drive items are invisible without `supportsAllDrives`/`includeItemsFromAllDrives`.
- Parallel writers on one sheet race; serialize writes or use a lock.
