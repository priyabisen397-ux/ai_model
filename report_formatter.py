
def build_complete_report(result):
    jm = result["job_matching"]
    sections = jm.get("sections", {})
    gaps = result.get("skill_gap_analysis", {})

    categories = ["required", "preferred", "soft"]

    report = {
        "report_id": result.get("report_id", "pending"),
        "ai_detection": result.get("ai_detection", {}),

        "job_description_analysis": {
            "total_skills": len(jm.get("job_skills", [])),
            **{
                category: sections.get(category, {}).get("total", 0)
                for category in categories
            }
        },

        "skill_matching": {
            "overall_match_percentage": jm.get("overall_match", 0),
            **{
                f"{category}_match_percentage":
                    sections.get(category, {}).get("coverage", 0)
                for category in categories
            }
        },

        "matched_skills": jm.get("matched_skills", []),

        "missing_skills": {
            category: gaps.get(category, {}).get("missing_skills", [])
            for category in categories
        },

        "skills_needing_verification": {
            category: [
                item.get("skill", item)
                if isinstance(item, dict) else item
                for item in gaps.get(category, {}).get(
                    "skills_needing_verification", []
                )
            ]
            for category in categories
        },

        "additional_resume_skills": jm.get("additional_skills", []),

        "skill_evidence": {
            category: sections.get(category, {}).get("skills", [])
            for category in categories
        },

        "candidate_suitability": result.get("candidate_suitability", {}),
        "disclaimer": result.get("disclaimer")
    }

    return report
