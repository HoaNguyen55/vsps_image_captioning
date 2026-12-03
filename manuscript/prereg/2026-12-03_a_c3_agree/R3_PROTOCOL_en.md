# Protocol for the new annotator, the investigator's copy (English)

- **Version:** 3, written on 3 December 2026 (Vietnam time).
- **Vietnamese original:** `R3_PROTOCOL.md`, same content. Where the two differ, the Vietnamese text is what the investigator follows, and the difference is reported as a fault in this copy.
- **In force:** from the moment the coordinator records this file's hash on the LOG. That LOG line must exist **before the new annotator's first session**. If the new annotator arrives before the line exists, the session waits until it does.
- **Who reads this file:** the investigator and the coordinator. **The new annotator never sees this file.** The new annotator receives only the passages in the box "For the new annotator" (section 9), which the investigator prints or opens on their own.

## 1. Why this protocol exists

The new annotator's answers can be used in the paper only if that person labels **independently**:
- nobody says anything about the study beyond the written guideline and the fixed messages;
- nobody watches the screen while the person labels;
- no other labelling page is open on the machine.

The earlier labelling of 150 images could not be used because the rater's screen was watched during labelling and the rater's account arrived after the fixed deadline. This protocol keeps those two things from happening again.

## 2. Who may be the new annotator

- Not an author of Paper A.
- Has not read Paper A, a draft, a result file, a slide or any other material of this study.
- Recommended: not the colleague who labelled 150 images on 18 November 2026.
- Reads Vietnamese, because the labelling page is in Vietnamese.
- The investigator records the facts asked in Q2: relation to the authors, how recruited, paid or not, languages read, and what the person has read about the study. The paper prints these facts.

## 3. The invitation

The investigator uses exactly this text, adding nothing:

> "I need someone to label images for a study. Each question is an image and the name of an object; you choose one of the buttons following a written guideline. In all about 10 to 20 hours, split into several sessions, on my computer. [Paid: … / Unpaid.]"

When inviting, the investigator **does not mention**: the paper's title; the study's aim or hypotheses; any result or figure; that there are check questions; whether an object is named in the descriptions; that he is re-labelling.

## 4. Written consent

Recommended: the new annotator signs the consent passage in section 9 **before the first session**. Without a signature, the person's answers are used in the paper only as aggregate figures and are not released (the default of Q7).

## 5. Before each session, in this order

1. The investigator tells the coordinator: **"R3 có mặt"** ("R3 is here").
2. The coordinator checks that this file's LOG line exists. If not, the session waits.
3. The coordinator runs the **one-server check** (commands in section 11):
   - no program is using ports 8790, 8791, 8792 or 8793;
   - the start-up file `~/.bashrc` has no line that starts a labelling page;
   - the line count and hash of the investigator's re-labelling file are recorded.

   **The investigator's re-labelling page (port 8791) stays closed for the whole of the new annotator's session.** If the check fails, the session does not start.
4. The coordinator starts the new annotator's page, exactly one, on port 8792, then checks that exactly one labelling-page program is running, with annotator name R3. The coordinator records the command and the start time on the LOG.
5. The investigator closes every other browser window and every open file on the machine, leaving a single tab: `http://localhost:8792/`.
6. The investigator hands the annotator **the existing written guideline** (the coordinator records its file name and hash in the same LOG line as this file) and **the fixed messages** of section 9. He hands over the text; **he does not explain it again aloud**.

## 6. During the session

**The investigator may:**
- stay in the room, but not sit beside the annotator and not look at the screen;
- for a technical problem (the page does not load, the machine hangs): call the coordinator, without reading any answer on the screen;
- when the annotator asks how to answer a question: say only message L3 of section 9.

**The investigator may not:**
- look at the screen or the annotator's answers;
- say anything about: the paper's title; the study's aim, hypotheses or results; any figure; that there are check questions or repeated questions; whether an object is named by the models or the descriptions; that he is re-labelling; which answer is right;
- praise or criticise speed or answers; hurry the annotator;
- open page 8791 or any other page or file on the machine during the session;
- use, or allow, any aid (search, dictionary, translation, artificial-intelligence tools).

**The annotator:** labels alone; uses no phone or tool to look things up; takes no screenshots.

**Practice round:** the annotator does the practice round on the page **before** the first main question. If some main questions are answered before the practice round, nothing is deleted or redone; the coordinator records how many, and the paper reports it.

**Breaks:**
- A short break of at most 30 minutes, in the room: the annotator minimises the browser window; the investigator does not touch the machine.
- A break longer than 30 minutes, or the annotator leaving the room: the session ends (section 7). Next time the annotator continues from where they stopped.
- Recommended, not required: sessions of at most 2 hours, with about 10 minutes' rest after each hour.

## 7. End of a session

1. The annotator says "xong buổi" ("session over"), or the break passes 30 minutes.
2. The investigator tells the coordinator.
3. The coordinator stops page 8792 and records on the LOG: the stop time; the line count and hash of the investigator's re-labelling file, which must be **unchanged** from the start; the line count and hash of the new annotator's file.
4. The investigator does not restart the page himself.

## 8. After each session

- **Within 24 hours:** the investigator writes the statement in the form of section 10.
- **Within 72 hours:** the annotator writes a few lines in the form L6 of section 9; the investigator passes them on **unedited** to the coordinator.
- **If a statement or account is missing or late, or a statement reports a departure** from this protocol: that session's answers are kept, labelled "not as registered" (post hoc), and the paper states the departure. This is the default; the investigator may choose instead to drop such a session entirely (Q5).
- **The investigator does not look at the new annotator's answers, and does not open that person's page, until both he and the new annotator have finished labelling.** The paper states that this is a commitment kept on trust.

## 9. Box "For the new annotator" (printed separately; only this part is given to the annotator)

> **L1. Before the first session.** "Thank you for agreeing. You will see one image at a time, each with the name of an object. You choose one of the buttons following the written guideline. Please read the guideline first, then do the practice round before the main part. You work alone, by what you see in the image; there is no time limit per question. Please do not use a phone, a dictionary, a search tool or an artificial-intelligence tool, and do not take screenshots."
>
> **L2. After the practice round.** "The practice round is over. Now you do the main part, in the same way. Your answers are saved automatically."
>
> **L3. When you ask how to answer a question.** "Please follow the written guideline and what you see in the image. I cannot explain more."
>
> **L4. Breaks.** "You can take a break at any time. For a short break, minimise the browser window. If the break is longer than 30 minutes, or you leave the room, this session ends, and next time you continue from where you stopped."
>
> **L5. End of a session.** "Thank you. Within 72 hours, please write a few lines in the form below."
>
> **L6. The annotator's account.** "Session on …, from … to … . I labelled alone: yes / no. Did anyone look at my screen: … . Apart from the written guideline and the printed messages, did anyone tell me anything about the questions or the study: … . Did I use a phone, a search tool or an artificial-intelligence tool: … . Anything unusual (page errors, interruptions, someone entering the room …): … . Signature: … ."
>
> **L7. When you have finished everything.** "You have finished. Thank you very much."
>
> **Consent.** "I, …, agree that my labelling answers may be used in a scientific paper as aggregate figures. My name will not be published. On releasing my answers (without my name and without timing information) with the paper: I agree / I do not agree. Date …, signature …"

## 10. The investigator's statement (after each session, within 24 hours)

> "Session of the new annotator on …, from … to … (Vietnam time).
> 1. The annotator labelled alone; I did not look at the screen and did not sit beside them: true / not true (details).
> 2. I gave only the written guideline and the printed messages. I said **nothing** about: whether an object is named or not (named and unnamed classes), the hidden check questions, the study's hypotheses, or any result: true / not true (state what was said).
> 3. No aid (search, dictionary, translation, artificial intelligence) was used; the browser had only the labelling page's tab open: true / not true.
> 4. My re-labelling page was not open during the session: true / not true.
> 5. Anything unusual: … .
> Signature: … ."

## 11. Technical part for the coordinator: the one-server check

Run from the repository root. Every output is recorded on the LOG. If any check fails, stop and do not start the page.

**Before starting the new annotator's page:**
```
ss -ltnp | grep -E ':(8790|8791|8792|8793)\b'       # must be empty (Paper B's pair server also uses 8792)
pgrep -af 'obj_rater/server.py'                      # must be empty
grep -n 'server.py' ~/.bashrc                        # must be empty
wc -l ~/vsps_labels/xm600_relabel_base/labels_PI2.jsonl
sha256sum ~/vsps_labels/xm600_relabel_base/labels_PI2.jsonl
```
(Top-up session: replace `xm600_relabel_base` with `xm600_relabel_topup` in every command. The top-up session opens only after the base session is finished. If `labels_PI2.jsonl` does not exist yet, record "absent".)

**Start the page** (in the background, keep the process id):
```
python3 tools/obj_rater/server.py --dir ~/vsps_labels/xm600_relabel_base --annotator R3 --port 8792
pgrep -af 'obj_rater/server.py'                      # exactly one line, with --annotator R3 and --port 8792
```

**Stop the page:** stop exactly that process, then:
```
ss -ltnp | grep -E ':(8790|8791|8792|8793)\b'       # must be empty
wc -l ~/vsps_labels/xm600_relabel_base/labels_PI2.jsonl    # must equal the value before
sha256sum ~/vsps_labels/xm600_relabel_base/labels_PI2.jsonl # must equal the value before
wc -l ~/vsps_labels/xm600_relabel_base/labels_R3.jsonl
sha256sum ~/vsps_labels/xm600_relabel_base/labels_R3.jsonl
```

**In reverse, before each of the investigator's re-labelling sessions:** the same "before" check; the new annotator's file line count and hash are recorded and must be unchanged after the investigator's session; the investigator's page runs on port 8791 only when the new annotator is not present.

Only line counts and hashes are read. Nobody reads the content of a label file while labelling is under way.

## 12. Deadline

The investigator chooses the deadline in Q1. Proposed default: **06:59 on 1 February 2027, Vietnam time** (23:59 UTC on 31 January 2027). The deadline does not replace "finished": the computations run only after both annotators have finished, unless the investigator answers "yes" to Q1 (b).
