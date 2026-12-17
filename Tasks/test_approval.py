
from app.approval import get_drafts, mark_as_sent

drafts = get_drafts()

if drafts:
    draft_id = drafts[0]["id"]

    print("Testing Draft ID:", draft_id)

    try:
        mark_as_sent(draft_id)
        print("FAIL: Draft moved to SENT")

    except ValueError as error:
        print("PASS:", error)

else:
    print("No DRAFT emails available for testing")
