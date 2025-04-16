
from .constants import BOT_WELCOME_MESSAGE, PYTHON_QUESTION_LIST


def generate_bot_responses(message, session):
    bot_responses = []

    current_question_id = session.get("current_question_id")
    if current_question_id is None:
        bot_responses.append(BOT_WELCOME_MESSAGE)


    success, error = record_current_answer(message, current_question_id, session)

    if not success:
        return [error]

    next_question, next_question_id = get_next_question(current_question_id)

    if next_question:
        bot_responses.append(next_question)
    else:
        final_response = generate_final_response(session)
        bot_responses.append(final_response)

    session["current_question_id"] = next_question_id
    session.save()

    return bot_responses


def record_current_answer(answer, current_question_id, session):
    '''
    Validates and stores the answer for the current question to django session.
    '''
    if current_question_id is None:
        return True, ""  # No question asked yet

    try:
        question_data = PYTHON_QUESTION_LIST[current_question_id]
    except IndexError:
        return False, "Invalid question ID."

    # Validate answer (case insensitive)
    valid_options = [option.lower() for option in question_data["options"]]
    if answer.strip().lower() not in valid_options:
        return False, "Please enter a valid option."

    # Store answer in session
    if "answers" not in session:
        session["answers"] = {}

    session["answers"][current_question_id] = answer.strip()
    session.save()

    return True, ""


def get_next_question(current_question_id):
    '''
    Fetches the next question from the PYTHON_QUESTION_LIST based on the current_question_id.
    Returns a tuple (question_text, question_id). If no more questions, returns (None, None).
    '''
    if current_question_id is None:
        next_question_id = 0
    else:
        next_question_id = current_question_id + 1

    if next_question_id < len(PYTHON_QUESTION_LIST):
        question_data = PYTHON_QUESTION_LIST[next_question_id]
        question_text = f"{question_data['question_text']}\nOptions: {', '.join(question_data['options'])}"
        return question_text, next_question_id
    else:
        return None, None  # No more questions



def generate_final_response(session):
    '''
    Creates a final result message including a score based on the answers
    by the user for questions in the PYTHON_QUESTION_LIST.
    '''
    answers = session.get("answers", {})
    total_questions = len(PYTHON_QUESTION_LIST)
    correct_count = 0

    for qid, user_answer in answers.items():
        correct_answer = PYTHON_QUESTION_LIST[int(qid)]["answer"]
        if user_answer.strip().lower() == correct_answer.strip().lower():
            correct_count += 1

    return f"🎉 Quiz completed! You scored {correct_count} out of {total_questions}."

