**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Responses.md.html)**

# Gimbal questions and responses

**[Find a challenge and read the answer](README.md#challenges-and-answers)** · [Raise a challenge](Verification.md#report-a-correction) · [Investigation](README.md) · [Presentation claims](Claims/Claims.md)

We follow **Open Source Analysis (OSA) 0.1 draft**, including its response rule. Every substantive reply must start with the actual question or objection. The [README](README.md#challenges-and-answers) lists outside questions and objections alongside the studies that address them. The table below tracks the dated replies that use the full response format, including our own follow-up.

| Response | Date | Question | Outcome |
|---|---|---|---|
| [Q05](Claims/CloudArc.md) | 24 Dec 2026 | Yannick Peings’s cloud tracks. Does pointing lower explain the bend? | Partly resolved. The earliest excess bend remains. [3D reconstruction](Gimbal3D.md). |
| [Q04](Claims/Leveling.md) | 22 Dec 2026 | How can we distinguish a change in pod elevation from image rotation, as Zaine M. asked? | We need an independent reference for level. The streaks give a conditional check. |
| [Q03](Claims/Tilt.md) | 22 Dec 2026 | Does Marik von Rennenkampff’s 0.4° panorama drop establish camera tilt or range? | Conditional. Leveling changes the result. A distant flight can reproduce the apparent drop. |
| [Q02](Claims/CloudStops.md) | 22 Dec 2026 | Our follow-up. Can a level flight match the clouds and give both apparent stops? | The stops persist with fixed leveling. The close cloud fit requires fitted roll. |
| [Q01](Studies/Reconstruction/timing/docs/TwoStops.md) | 22 Dec 2026 | Can the two stops described by Peings coincide with the two turns? | Possible horizontally. Radar timing remains open. |

## Adding a response

1. Save the question, date, source and version where permitted. Use a single issue for related studies. Record pending questions there, even if no answer is ready. Credit the contributor and protect private details.
2. Open the article with its title and **Question** or **Objection**. Give the original wording or a labeled summary, with qualifications and source. Distinguish any question we infer. Put navigation after the exchange.
3. Under **Answer**, give the conclusion first. Check the premises against the evidence. Cite the relevant earlier result and limit directly. Show new tests, conditional calculations and what the alternatives explain.
4. Finish with **Outcome**. Date the decision, give the review status and say what changed or remains open. Link relevant checks and corrections. Record the owner and date of any promised update. Keep earlier decisions visible.
5. Link the response here and in [Challenges and answers](README.md#challenges-and-answers). Include the contributor, source, question and short outcome there. Label our own follow-ups. Link the answer from the relevant discussion when it is published. Correct standalone studies and affected claims separately. The study need not repeat the question. Run [the short checks](Verification.md#run-the-short-checks) and compare the opening with the source by hand.

See the [OSA procedure](https://github.com/MickWest/Open-Source-Analysis/blob/82eef1deaf8ef6a5d503844e28bd5c5b26ddc9db/docs/Responses.md) and [response rule](https://github.com/MickWest/Open-Source-Analysis/blob/82eef1deaf8ef6a5d503844e28bd5c5b26ddc9db/docs/Standard.md#responses). The [format test](tests/test_responses.py) checks the order and presence of the sections. Reviewers check the substance.
