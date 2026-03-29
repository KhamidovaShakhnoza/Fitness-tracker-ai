def generate_fitness_advice(user, message):
    message = message.lower()

    if "lose weight" in message:
        return "Focus on cardio + calorie deficit."

    elif "gain muscle" in message:
        return "Focus on strength training + protein intake."

    elif "plan" in message:
        return "3 days strength, 2 days cardio, 2 rest days."

    elif "workout" in message:
        return "Mix cardio and strength training."

    return "Ask me about fitness goals 💪"