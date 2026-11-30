<!--
  Judge Q&A prep (docs/06 §4, docs/09 §4.11). The 15 hardest questions, each with a 2–3 sentence answer.
  "If pressed" lines are optional follow-ups, not part of the answer. Rehearse aloud before Round 3.
  Numbers only from research/SOURCES.md, docs/submission/sources_addendum.md, docs/01 §6–7, scenario_results.md, the stats page and the testing log.
  Labels: POTENTIAL / EXPECTED / DEMONSTRATED. Product name is a placeholder from shared/brand.json ("Haq Saathi" today).
-->

# Judge Q&A: the 15 hardest questions

**1. How accurate is it, really?**
On 79 scripted conversations written by our team (77 with an expected cause), the rules pick the expected cause every time. That shows the rules behave as designed, not real-world accuracy. Real-world accuracy comes from the expert check, `[[TESTING: y of z slips judged correct by a bank/BC/CSC expert]]`, and then from the pilot, where the KPI is whether the office on the slip is the one that fixed it.
*If no expert check happened, say instead:* "We haven't had an expert check yet. That is the first thing the pilot measures."

**2. What happens when it's wrong?**
It is designed to fail safe. It confirms the story, reads back any fact below 0.8 confidence, and labels unverified rules "please confirm at the counter". When the facts don't point to one cause, it says "I'm not sure", lists the questions to ask at the counter, and adds a complaint draft.

**3. Why not just use an LLM for the diagnosis?**
An LLM can invent an office or a document, and for someone spending a day's wage on the trip that risk is not acceptable. ARMMAN's FormBharo preprint (August 2026) also reports that real speech-recognition errors cut LLM form-filling accuracy by up to about 41 points. So the AI only extracts facts, and sourced rules decide, with a "Why this answer?" panel that shows which one.

**4. You have no government data access. How can you diagnose anything?**
We can't see anyone's real status, and the slip says so. The diagnosis comes from the person's story, what the bank or SMS told them, and in helper mode a status string read off the screen. Our bank-side causes come from the government's PFMS rejection-remedies list and RBI's December 2024 circular; the pension and LPG causes rest on news reports and are labelled accordingly.

**5. Procedures differ by state. How do you handle that?**
Every cause carries its source and a last-verified date, and unverified ones say "confirm at the counter". Several pension routes are sourced for Rajasthan only, and we label them that way. The rules are data files, so adding a state's procedure means adding one sourced entry and one test scenario.

**6. What about privacy?**
The app never asks for a full Aadhaar or account number, OTP or PIN. If someone starts saying one, it interrupts, and the server redacts it before anything is logged, stored or sent to a model. No audio is stored, and slips stay on the person's own phone.
*If pressed:* Chrome's built-in speech recognition sends audio to Google, and the tap-only path sends no audio at all. We use Sarvam speech-to-text only where Chrome's is unavailable until Sarvam's retention terms are confirmed.

**7. Kisan e-Mitra already exists. Why build this?**
Kisan e-Mitra covers PM-KISAN only and has per-farmer data we don't, so for PM-KISAN we complement it and point people to it. Our core users are pensioners and LPG households, and our research found no voice diagnostic for them. We also give a printed slip and bank form for the counter, not a status message.
*If pressed:* an October 2026 OAJMR study says e-Mitra's published query counts measure activity, and that the public record isn't enough to infer outcomes. That is why we measure trips to resolution.

**8. QuickLink-DBT and HaqSetu exist. How are you different?**
QuickLink-DBT (SIH 2025 runner-up, per its README) is an undeployed IVR and WhatsApp demo for one scholarship confusion. HaqSetu (June 2026) is a text-only prototype that checks rejections and prints a plan. We take a spoken story across pensions, LPG, PM-KISAN and scholarships, map it to 16 sourced causes plus an honest fallback, print the slip and the bank's consent form, and run with no API keys.

**9. Who pays?**
These are untested assumptions. Banks and BC networks could pay per resolved DBT case, CSC and agent networks a helper-mode subscription, and states could license anonymised, aggregated failure data by block and cause. The app stays free for citizens.

**10. How big can this get, and what about people without smartphones?**
The POTENTIAL reach is 3.09 crore NSAP pensioners (PIB, November 2025), plus PM-KISAN farmers and about 3 crore LPG consumers not authenticated in September 2026 (our arithmetic from ThePrint/PTI). We reach them through helpers first: the 5 lakh+ CSCs onboarded for PM-KISAN (PIB), BC agents and NGOs. The Round 3 plan adds a call and missed-call line on the same engine for feature phones.

**11. What if Sarvam gets expensive or goes down?**
Nothing breaks, because the whole product already runs with no keys: browser speech, a keyword extractor and picture tiles. Sarvam had an outage of about three hours across all its APIs on 26 March 2026 (third-party monitor isdown.app), which is why the keyless path is the default. Our EXPECTED cost from Sarvam's published prices is about ₹4 per all-Sarvam conversation, against nothing for the keyless path.

**12. Is the Odisha outage, your "don't travel" example, still happening?**
Not as a statewide outage, and our data says so. OrissaPOST reported on 10 November that about 19 lakh beneficiaries' issues had been addressed, so we marked the entry resolved, and it no longer overrides anyone's diagnosis. A village where everyone is still unpaid still gets "don't travel, escalate" through the "are others affected?" question.

**13. Some of your rules are unverified. Why ship them?**
They are real, reported failure modes, such as failed fingerprints and people wrongly marked dead in Rajasthan (ThePrint), and the alternative is silence. Each one is labelled "please confirm at the counter" and never presented as certain. Our verification log records what each source does and doesn't confirm, and the remaining checks need a bank officer and two helpline calls.

**14. Has any real user actually used it?**
`[[TESTING: We tested with n people; x of n finished unaided; median time to slip m:ss; a bank/BC/CSC person agreed with y of z slips.]]` It is small-n, and we claim only what we measured.
*If no user tests happened, say instead:* "Not yet. So far we have 79 scripted scenarios and 34 browser tests at phone size, and real-user testing with CSC helpers is the first step of the pilot."

**15. Will a bank clerk actually accept your slip and form?**
We don't claim they must. The slip is guidance in the precise English a clerk uses, and the consent form follows a published bank form's layout. It says on its face that if the branch prefers its own form, the person should fill that one with the same information. `[[TESTING: expert verdict on the form]]`
*If no expert has seen it, say instead:* "No branch has reviewed it yet, so it's marked unverified in our data."
