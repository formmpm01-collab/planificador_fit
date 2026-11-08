def exercise_volume(exercise):
    details = exercise.get("set_details")
    if details:
        return sum(
            entry["weight_kg"] * entry["reps"] for entry in details
            if entry.get("weight_kg") is not None and entry.get("reps") is not None
        )
    return exercise["sets"] * exercise["reps"] * exercise["weight_kg"]
