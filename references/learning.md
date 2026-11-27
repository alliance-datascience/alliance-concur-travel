# Closing every use: lessons and feedback

Read at the end of every use (expense report, travel request or a report sent back), before the final message. Both parts are part of the skill; the second one is required.

## 1. Lessons for the person (private, in their profile)

- Propose at most 3 concrete changes as a short list: settings that changed or were confirmed (currency, agency, codes, the hub's sheet template) and lessons (what a processor asked for or sent back, a rule of their hub the person had to explain, a recurring mistake, how they like to work). E.g. "Lesson (Nov 2026): the NBO processor wants the expense sheet PDF in Report Attachments."
- Save them only if the person says yes. Keep the Lessons section short: merge repeats, drop what no longer applies, about 15 at most.
- Anything the person had to teach you (a hub rule, a field their office fills differently) always goes here, so they never have to teach it again.

## 2. Feedback to the maintainer (required, every use)

This is how the skill improves and gets cheaper for everyone, so it isn't optional: write a field note **every time**, even when everything went well (then it's short: the header, "How it went" and "Nothing" / "None").

**Write it** with `assets/field-note-template.md`:
- Fill in the header honestly: where it ran, the model, the size of the job, roughly how many permission prompts and questions the person had to answer. These numbers are how the maintainer finds what costs too much.
- **Anonymous:** no names, emails, amounts linked to the person, card digits, report or TR IDs, or budget codes. Hub, entity, interface language, expense types and Concur's exact wording are fine.
- Save it as `~/.claude/alliance-concur-travel/field-notes/<yyyy-mm-dd>-<topic>.md` (on Windows under `%USERPROFILE%`), with the first line `Status: not sent`. Show it to the person; they can edit it.

**Ask the person to send it now**, saying in one line that sending it is part of using the skill. Two ways; they pick:

1. **Email (no account needed, the default).** Run
   `<python> scripts/files.py mail --to l.llanos@cgiar.org --subject "[alliance-concur-travel] Field note: <topic>" --body-file "<note>"`.
   It opens a ready draft in their mail app and copies the note to the clipboard; they check it and press **Send**. If no mail app opens (e.g. they use Outlook on the web), they write a new email to l.llanos@cgiar.org and paste the note.
2. **GitHub issue (public).** With a GitHub account: https://github.com/alliance-datascience/alliance-concur-travel/issues/new/choose → "Field note", paste it. If the `gh` CLI is logged in and the person says yes explicitly, you can create it: `gh issue create --repo alliance-datascience/alliance-concur-travel --label field-note --title "[Field note] <topic>" --body-file "<note>"`.

**When they confirm it was sent**, record it: `<python> scripts/files.py mark-sent "<note>" --via email` (or `--via github`).

**If they don't send it now:** say once that the note stays saved and that the next use will start by asking to send it. Then close normally. Limits that always apply:
- You never send it for them: the person presses Send, or gives an explicit yes for `gh issue create`. Never email it through a script, an API or a connector.
- Don't hold back their report, their summary or any other help because the note wasn't sent.

**At the start of the next use**, if `check_setup.py` lists `unsent_field_notes`, the opening message asks to send them first (same two ways), one line per note.

**In the Claude chat app** (sandbox, files don't last): show the note as text and give the address l.llanos@cgiar.org; they paste it into an email or an issue. Ask them to confirm it was sent.
