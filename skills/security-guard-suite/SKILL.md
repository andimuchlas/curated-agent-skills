---
name: security-guard-suite
description: Comprehensive security audit, hardening, and automated penetration testing suite. Covers OWASP Top 10 vulnerabilities (SQLi, XSS, SSRF, IDOR, Broken Authentication), AI agent security (prompt injection, tool poisoning, privilege escalation), and security compliance. Use when auditing code or an API for vulnerabilities, hardening auth/input handling, reviewing an LLM agent for prompt injection, or running an authorized pentest.
---

# Security & Penetration Testing Suite

A unified framework for auditing codebases, hardening APIs, safeguarding AI agents, and conducting penetration testing against web services.

When securing or auditing code, locate the corresponding topic in `references/audits-and-hardening/<topic>/SKILL.md`.

---

## Catalog & Quick Navigation

| Topic | Subpath | Description |
| :--- | :--- | :--- |
| **security-audit** | `audits-and-hardening/security-audit` | Comprehensive security reviews of codebases, APIs, CLI daemons, dependencies, and configuration files. |
| **security-and-hardening** | `audits-and-hardening/security-and-hardening` | Hardening input handlers, authentication flows, session cookies, database access, and data sanitization. |
| **agentic-security-audit** | `audits-and-hardening/agentic-security-audit` | Specialized defense for LLMs and AI agents: prompt injection, insecure direct tool access, tool poisoning, and data exfiltration. |
| **shannon-pentester** | `audits-and-hardening/shannon-pentester` | Structured web application penetration testing for OWASP Top 10 vulnerabilities. |
