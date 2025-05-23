import random
import re
import string

from django import template

from chat.utils import AbusiveWordChecker

register = template.Library()


@register.filter
def mask_abusive_content(message_obj, viewer):
    sender = message_obj.user
    tagged = message_obj.tagged_users.all()
    content = message_obj.content
    words = content.split()
    tagged_ = []
    for tagged_user in tagged:
        tagged_.append(tagged_user.username)

    if tagged_:
        processed = []
        for word in words:
            clean = re.sub(r"[^a-zA-Z]", "", word.lower())
            is_abusive_ = AbusiveWordChecker(clean)
            if is_abusive_.check():
                if viewer == sender or viewer.username in tagged_:
                    processed.append(word)
                else:
                    all_chars = string.ascii_letters + string.digits + "#$%^&*!@"
                    processed.append('#' + ''.join(random.choice(all_chars) for _ in range(len(word)-1)))
            else:
                processed.append(word)
        return " ".join(processed)
    else:
        return content
