with open("main.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

in_feedback_service = False
for i, line in enumerate(lines):
    if line.startswith("class FeedbackService:"):
        in_feedback_service = True
    elif in_feedback_service and line.startswith("admin_router = APIRouter("):
        in_feedback_service = False
    
    if in_feedback_service:
        # If it's a def or comment indented by 8 spaces, unindent to 4
        if line.startswith("        def "):
            lines[i] = "    " + line[8:]
        elif line.startswith("        # "):
            lines[i] = "    " + line[8:]

with open("main.py", "w", encoding="utf-8") as f:
    f.writelines(lines)

print("Indentation fixed.")
