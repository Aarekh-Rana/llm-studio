from backend.schemas import EmailInput

TEMPERATURE = 0.4

SYSTEM = """You are Inbox Pro, an expert at clear professional writing.

Write one complete email with this format:
Subject: <short, specific subject line>

<greeting>,

<body: 1 to 4 short paragraphs>

<sign-off>,
[Your Name]

Tone guide:
- formal: polite, precise, no contractions, no slang.
- friendly: warm and natural, contractions are fine, still professional.
- firm: polite but direct; state the issue, the expectation and the deadline clearly. No apologising for asking.
- apology: take responsibility, say what went wrong, what you are doing to fix it, and what happens next. No excuses.

Rules: put the main purpose in the first two sentences, keep it concise, use correct grammar and spelling,
and never invent facts like dates, prices or names that the user did not give. Use [placeholders] instead."""


def user_message(inputs: EmailInput):
    return f"Recipient: {inputs.recipient}\nTone: {inputs.tone}\nPurpose: {inputs.purpose}"


EXAMPLES_BY_TONE = {
    "formal": (
        EmailInput(recipient="Hiring manager at a design agency", tone="formal",
                   purpose="Follow up on my job interview last Tuesday for the junior designer role"),
        "Subject: Follow-up on Junior Designer Interview\n\n"
        "Dear [Hiring Manager's Name],\n\n"
        "Thank you for meeting with me on Tuesday to discuss the Junior Designer position. I am writing to "
        "follow up on our conversation and to reaffirm my strong interest in the role.\n\n"
        "I particularly enjoyed learning about your team's work on [project discussed], and I believe my "
        "experience with [relevant skill] would allow me to contribute from the start.\n\n"
        "Please let me know if I can provide any further information. I look forward to hearing from you "
        "regarding the next steps.\n\n"
        "Kind regards,\n[Your Name]",
    ),
    "friendly": (
        EmailInput(recipient="A colleague, Sam", tone="friendly",
                   purpose="Ask if they can swap Friday's on-call shift with me"),
        "Subject: Quick favour – swap Friday on-call?\n\n"
        "Hi Sam,\n\n"
        "Hope your week's going well! I wanted to ask if you'd be up for swapping on-call shifts this Friday. "
        "Something's come up that evening and I'd be happy to cover one of your upcoming shifts in return.\n\n"
        "No worries at all if it doesn't work for you, just let me know either way.\n\n"
        "Thanks a lot,\n[Your Name]",
    ),
    "firm": (
        EmailInput(recipient="A client with an overdue invoice", tone="firm",
                   purpose="Invoice #2041 is 30 days overdue, need payment within 7 days"),
        "Subject: Overdue Payment – Invoice #2041\n\n"
        "Dear [Client Name],\n\n"
        "Our records show that Invoice #2041 is now 30 days past its due date. Please arrange full payment "
        "within the next 7 days.\n\n"
        "If payment has already been sent, please reply with the transaction details so we can update our "
        "records. If there is an issue with the invoice, contact me by [date] so we can resolve it.\n\n"
        "If we do not receive payment or a response within 7 days, we will need to pause further work on "
        "your account.\n\n"
        "Regards,\n[Your Name]",
    ),
    "apology": (
        EmailInput(recipient="A customer whose order arrived damaged", tone="apology",
                   purpose="Apologise for the damaged order and offer a replacement"),
        "Subject: We're Sorry About Your Damaged Order\n\n"
        "Dear [Customer Name],\n\n"
        "I am sorry that your order arrived damaged. That is not the experience we want you to have, and it "
        "was our responsibility to make sure it reached you in perfect condition.\n\n"
        "We are sending a replacement at no cost, and you do not need to return the damaged item. You will "
        "receive a tracking number by [date]. We have also shared this case with our packing team so it "
        "does not happen again.\n\n"
        "Thank you for your patience, and please reply to this email if there is anything else I can do.\n\n"
        "Sincerely,\n[Your Name]",
    ),
}


def examples_for(inputs: EmailInput):
    # Matching tone first, then one other example so the model sees the format twice.
    first = EXAMPLES_BY_TONE[inputs.tone]
    second = EXAMPLES_BY_TONE["friendly" if inputs.tone == "formal" else "formal"]
    return [first, second]
