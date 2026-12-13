
import sys
import json
import re
import unicodedata


def normalize_text(text):
    """
    Normalize text for consistent skill comparison.
    Handles capitalization, hyphens, punctuation,
    and extra whitespace.
    """
    text = unicodedata.normalize("NFKC", str(text)).lower()

    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def get_skill_variants(skill):
    """
    Generate basic formatting variations without
    maintaining a predefined vocabulary.
    """
    normalized = normalize_text(skill)

    variants = {normalized}

    # Treat 'communication' and 'communication skills'
    # as equivalent.
    if normalized.endswith(" skills"):
        variants.add(normalized[:-7].strip())
    else:
        variants.add(normalized + " skills")

    return variants


def extract_skills(data):
    try:
        resume_text = data.get("resume_text", "")
        required_skills = data.get("required_skills", [])

        if not resume_text.strip():
            return {
                "success": False,
                "message": "No resume text provided."
            }

        if not isinstance(required_skills, list) or not required_skills:
            return {
                "success": False,
                "message": "No required skills provided."
            }

        normalized_resume = " " + normalize_text(resume_text) + " "

        extracted_skills = []

        for skill in required_skills:

            variants = get_skill_variants(skill)

            for variant in variants:

                if not variant:
                    continue

                normalized_skill = " " + variant + " "

                if normalized_skill in normalized_resume:
                    extracted_skills.append(skill)
                    break

        return {
            "success": True,
            "skills": extracted_skills,
            "total_skills": len(extracted_skills),
            "total_required": len(required_skills)
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }


if __name__ == "__main__":
    try:
        data = json.loads(
            sys.stdin.buffer.read().decode("utf-8")
        )

        result = extract_skills(data)

        print(json.dumps(result, ensure_ascii=True))

    except Exception as error:
        print(json.dumps({
            "success": False,
            "message": str(error)
        }, ensure_ascii=True))
