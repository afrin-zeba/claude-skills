# role-based-interview-coach

A Claude Code skill that turns a LinkedIn job description into an interview prep kit with model answers for that specific role.

## What it does

- Fetches the job description from a LinkedIn job URL. If LinkedIn blocks the fetch, it asks you to paste the text.
- Works out the role type (IC, lead or manager), the seniority, the top 5 technical domains, behavioral signals and the company tier.
- Generates a prep kit:
  - **Technical questions (8+):** why they ask it, a model answer, follow-up probes and a trap to avoid
  - **Scenario based questions (5+):** STAR answers tied to the job's responsibilities
  - **Behavioral questions (5+):** STAR answers with concrete results
  - **Questions to ask the interviewer (5)**
  - **Cheat sheet:** must-know topics ranked by how strongly the job description stresses them, plus red flags and one thing to memorize
- If you add your resume or LinkedIn PDF, it adds a **Gap Watch** section listing the job requirements your profile is missing.
- Works for any role, including engineering, product, data, design and management.

## Install

```bash
git clone https://github.com/afrin-zeba/claude-skills.git
cd claude-skills
cp -r role-based-interview-coach ~/.claude/skills/
```

## How to run

- `/role-based-interview-coach <linkedin-job-url>`
- Or describe what you want, for example: "prepare me for this role <url>" or "what will they ask for this job?"
- URL format: `https://www.linkedin.com/jobs/view/<job-id>/`
- Optional: attach your resume PDF to get the gap analysis.

## Files

- `SKILL.md`: the skill's instructions
- `references/company-tiers.md`: how the interview bar is set for each company tier
