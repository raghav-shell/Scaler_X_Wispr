<!--
  Demo video script (docs/06 §3). Hard limit for the hackathon: 3:00; our target: ≤ 2:50, never over 2:55.
  YouTube, unlisted or public, must play when logged out. 1080p, clear audio, English captions burned in.
  Product name is a placeholder from shared/brand.json ("Haq Saathi" today).
  No real faces without written consent; no real Aadhaar/account numbers on screen (use obviously fake ones).
-->

# Demo video script (target 2:50)

## What to record before editing (checklist)

All on the **keyless build** (`docker compose up --build`, no `.env`), so the video shows exactly what judges will run. If you use the optional live link, record from the same commit.

| # | Clip | How | Length to capture |
|---|---|---|---|
| A | B-roll: elderly hands with a passbook, a bank queue from behind, a printed English SMS | Own footage with consent, or simple graphics/stock with a licence. No identifiable faces without consent | 20 s |
| B | Home screen on a real Android phone in Chrome, status chip visible ("SARVAM_API_KEY not set — using browser speech") | Screen record (Android screen recorder) | 10 s |
| C | **Live G1 by voice:** tap Haan at consent → press mic → say *"Meri budhapa pension teen mahine se nahi aayi"* → confirm "Haan ji" → three questions ("Sirf meri" / "Nahi pata" / "Angootha nahi laga tha e-Mitra pe") → spoken explanation → "Parchi banaiye" | Real phone, Chrome, quiet room. Show the mic states (listening / thinking / speaking). **Fallback if live speech fails:** Demo → G1 (scripted turns through the real engine); say so in the caption: "Demo Mode: scripted speech, real engine" | 60–70 s raw |
| D | **Sensitive-number interruption:** at a question, say an obviously fake 12-digit number ("ek do teen char…") → the app stops and says *"पूरा नंबर मत बोलिए, सिर्फ़ आखिरी 4 अंक काफ़ी हैं"*, and the transcript shows it redacted | Same phone | 8 s |
| E | **Slip screen** for G1 → tap PDF → the A5 PDF opens; zoom on: office, exact sentence (Hindi + English), documents, "please confirm at the counter" flag | Screen record | 15 s |
| F | **Practice what to say:** tap the 🔊 button; the counter sentence plays slowly, phrase by phrase | Screen record **with phone audio** | 5 s |
| G | **Printed slip handed across a table** (printed from the PDF), hands only | Camera | 4 s |
| H | **G5 bank form:** Demo → G5 "Pension never came, Aadhaar not seeded" → slip → "Bank form" → the A4 consent form, Aadhaar and account boxes visibly **blank** | Screen record (G1 has no form; only the two Aadhaar-seeding causes do) | 8 s |
| I | **Tap-only G3 (LPG):** mic off, tiles only: Gas cylinder → Paying full price → Haan → "Not done" → explanation | Screen record | 12 s |
| J | **G2 "don't travel":** Demo → G2 "Whole village's pension stopped" → explanation says no bank visit → escalation draft | Screen record | 8 s |
| K | **Why this answer?** panel open on any decision: facts used, rule matched with its source, causes ruled out | Screen record | 4 s |
| L | Testing montage: hands of testers using the app, the expert reading slips (consent recorded) | Camera, from the user tests | 15 s |
| M | Terminal: `docker compose up --build` on a fresh clone, then the browser on http://localhost:3000 | Screen capture, sped up | 6 s |

## Shot list, voice-over and captions

Voice-over (VO) is in English, read at a calm pace. On-screen captions are burned in. Hindi speech in the app is captioned in English. Timings are the edited cut.

| Time | Shot (clip) | Voice-over | On-screen text / captions |
|---|---|---|---|
| 0:00–0:18 | A: passbook, queue, English SMS | "Over three crore Indians get a government pension. When the money stops, nobody tells them why, or which office can fix it." | "3.09 crore NSAP pensioners (PIB, Nov 2025)". Then: "Survey of 13,166 PM-KISAN farmers: 55% didn't know why a payment was missed · 89% didn't know the grievance number (MicroSave)" |
| 0:18–0:30 | B: home screen on the phone | "Haq Saathi: tell your problem in Hindi, by voice. That's it." | "Haq Saathi · Spoken in your language, printed in theirs." Small: "Running with no API keys" |
| 0:30–1:25 | C: live G1 by voice (edited, keep the mic states) | (Light VO over the conversation; let the app's Hindi voice be heard.) "She just says her pension hasn't come for three months. The app reads it back to confirm, then asks at most three short questions: is it only her, did she give her life certificate, did her fingerprint fail. Every answer can also be a tap on a picture." | Captions of both sides, e.g. "My old-age pension hasn't come for three months." / "Has the money of other people in the village also stopped?" / "Only mine." / "My thumb didn't work at e-Mitra." Then the app's explanation, captioned: "Older people's thumb or face often doesn't scan, so verification gets stuck. There is another way." + on screen: "Block office (rural: BDO; urban: SDM)" Corner tag if Demo Mode was used: "Demo Mode: scripted speech, real engine" |
| 1:25–1:31 | D: sensitive-number interruption | "And if someone starts saying their full Aadhaar number, it stops them." | "Never stores Aadhaar, account numbers or OTPs. Redacted before anything is logged." |
| 1:31–1:58 | E → F → G → H: slip, PDF, practice, printed slip, G5 form | "Then the slip: which office, the exact sentence to say in Hindi and in English for the clerk, and the documents to carry. She can practise the sentence first. For Aadhaar-seeding problems, it also prints the bank's consent form, with the Aadhaar number left blank for her to write by hand. Spoken in your language, printed in theirs." | Highlight boxes: "Office" · "Say this" · "Carry" · "Please confirm at the counter" (this cause is unverified; sourced for Rajasthan only). On H: "Aadhaar & account boxes always blank" |
| 1:58–2:18 | I → J → K: tap-only LPG, G2 don't travel, Why panel | "It works by taps alone, here for an LPG cylinder at full price. When the whole village is affected, it says: don't go to the bank, escalate, and drafts the complaint. And 'Why this answer?' shows which sourced rule decided." | "Tap-only: no mic needed" · "State-side problem → don't travel, escalate" · "Rules with sources decide, not the AI" |
| 2:18–2:36 | L: testing montage + numbers | **Use Version 2 for Round 2 (no user tests were run).** Version 1 (after user tests): "We tested it with `[[TESTING: n]]` people. `[[TESTING: x]]` finished on their own, and a `[[TESTING: bank agent / CSC operator]]` agreed with `[[TESTING: y of z]]` slips." **Version 2 (if user tests aren't done, uses only measured suite results):** "We test every rule with seventy-nine scripted conversations. All of them pass, and so do thirty-four browser tests at phone size." | V1: "`[[TESTING: n]]` testers · `[[TESTING: x/n]]` unaided · expert agreed `[[TESTING: y/z]]` (small n)". V2: "Scenario suite 79/79 · golden flows 21/21 (voice, tap-only, simulated mishearing) · e2e 34/34. Scripted tests, not real users" |
| 2:36–2:50 | M: docker compose up → app on :3000; end card | "It runs from one command with no API keys. Sourced rules decide. Next: a phone line for feature phones." | "docker compose up → localhost:3000 · no keys needed" · End card: "Haq Saathi · Team RE:SET · Spoken in your language, printed in theirs." + repo URL |

**Total: 2:50** (5 s of margin under 2:55).

## Voice-over only (for timing and for the narrator)

> Over three crore Indians get a government pension. When the money stops, nobody tells them why, or which office can fix it.
>
> Haq Saathi: tell your problem in Hindi, by voice. That's it.
>
> She just says her pension hasn't come for three months. The app reads it back to confirm, then asks at most three short questions: is it only her, did she give her life certificate, did her fingerprint fail. Every answer can also be a tap on a picture.
>
> And if someone starts saying their full Aadhaar number, it stops them.
>
> Then the slip: which office, the exact sentence to say in Hindi and in English for the clerk, and the documents to carry. She can practise the sentence first. For Aadhaar-seeding problems, it also prints the bank's consent form, with the Aadhaar number left blank for her to write by hand. Spoken in your language, printed in theirs.
>
> It works by taps alone, here for an LPG cylinder at full price. When the whole village is affected, it says: don't go to the bank, escalate, and drafts the complaint. And "Why this answer?" shows which sourced rule decided.
>
> We test every rule with seventy-nine scripted conversations. All of them pass, and so do thirty-four browser tests at phone size.
>
> It runs from one command with no API keys. Sourced rules decide. Next: a phone line for feature phones.

Timing check (30 Nov, macOS `say` at its default rate ≈ 175 words per minute): the VO above reads in about **1:27** (231 words, measured with `say -o vo.aiff` + `afinfo`). That leaves room in the 0:30–1:25 segment for the app's own Hindi lines, which carry most of the G1 demo. If the live G1 runs long, cut the pauses between turns, not the confirm step or the explanation.

## Honesty rules for the edit

- Do not show or say any number that is not in this script, `docs/submission/scenario_results.md`, `testing_results.md` or `/api/stats` for the tester sessions.
- The 55% and 89% figures are about **PM-KISAN farmers** (MicroSave), not pensioners. Keep the on-screen label.
- If G1 is shown with Demo Mode, label it "scripted speech, real engine".
- Keep the "please confirm at the counter" flag visible on the G1 slip. That cause is unverified (sourced for Rajasthan only).
- Respect the "Do not use" list in docs/06 §2 (an unconfirmed circular number, an unsourced eKYC percentage, a legal claim about clerks), and describe the VB-G RAM G figure only as a "net drop".
