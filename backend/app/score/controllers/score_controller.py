from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
import traceback
from typing import Optional
from app.score.models.score_model import ScoreResponse, ScoreRequest
from app.score.models.resume_model import ResumeData, PersonalInfo, Education, Experience, Project, Certification
from app.score.services.score_service import score_resume_data
from app.score.services.parser_service import extract_text_from_file
from app.score.services.llm_service import parse_resume_text
from app.database import get_database

router = APIRouter(prefix="/api/score", tags=["Resume Scoring"])


@router.post("", response_model=ScoreResponse)
async def score_uploaded_resume(
    file: UploadFile = File(...),
    job_description: Optional[str] = Form(None),
):
    try:
        contents = await file.read()
        text = extract_text_from_file(contents, file.filename)


        parsed = await parse_resume_text(text)

        resume_data = ResumeData(**parsed)

        result = await score_resume_data(
            user_id="test-user",   # since auth removed
            resume_data=resume_data,
            job_description=job_description,
        )
        return result

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# @router.post("/from-db/{resume_id}", response_model=ScoreResponse)
# async def score_saved_resume(
#     resume_id: str,
#     request: ScoreRequest = None,
# ):
#     """Score a resume from the user's saved resumes in the database."""
#     db = get_database()
#     try:
#         resume_doc = await db.resumes.find_one({"_id": resume_id})
#         if not resume_doc:
#             raise HTTPException(status_code=404, detail="Resume not found")

#         builder_data = resume_doc.get("data", {})
#         pi = builder_data.get("personalInfo", {})

#         full_name = f"{pi.get('firstName', '')} {pi.get('lastName', '')}".strip()
#         location = ", ".join(p for p in [pi.get("city", ""), pi.get("state", "")] if p)

#         skills_raw = builder_data.get("skills", {})
#         if isinstance(skills_raw, dict):
#             all_skills = (
#                 skills_raw.get("technical", [])
#                 + skills_raw.get("soft", [])
#                 + skills_raw.get("languages", [])
#             )
#         elif isinstance(skills_raw, list):
#             all_skills = skills_raw
#         else:
#             all_skills = []

#         resume_data = ResumeData(
#             personal_info=PersonalInfo(
#                 full_name=full_name,
#                 email=pi.get("email", ""),
#                 phone=pi.get("phone", ""),
#                 location=location,
#                 linkedin=pi.get("linkedin", ""),
#                 portfolio=pi.get("website", ""),
#                 summary=builder_data.get("professionalSummary", ""),
#             ),
#             experience=[
#                 Experience(
#                     company=e.get("company", ""),
#                     position=e.get("position", ""),
#                     start_date=e.get("startDate", ""),
#                     end_date=e.get("endDate", ""),
#                     description=e.get("description", ""),
#                 )
#                 for e in builder_data.get("workExperience", [])
#             ],
#             education=[
#                 Education(
#                     institution=e.get("institution", ""),
#                     degree=e.get("degree", ""),
#                     field_of_study=e.get("fieldOfStudy", ""),
#                     start_date=e.get("startDate", ""),
#                     end_date=e.get("endDate", ""),
#                 )
#                 for e in builder_data.get("education", [])
#             ],
#             skills=all_skills,
#             projects=[
#                 Project(
#                     name=p.get("name", ""),
#                     description=p.get("description", ""),
#                     technologies=p.get("technologies", []),
#                 )
#                 for p in builder_data.get("projects", [])
#             ],
#             certifications=[
#                 Certification(name=c) if isinstance(c, str) else Certification(name=c.get("name", ""))
#                 for c in builder_data.get("certificate", [])
#             ],
#         )

#         jd = request.job_description if request else None

#         result = await score_resume_data(
#             user_id=resume_doc.get("user_id", "unknown"),
#             resume_data=resume_data,
#             resume_id=resume_id,
#             job_description=jd,
#         )
#         return result
#     except HTTPException:
#         raise
#     except ValueError as e:
#         raise HTTPException(status_code=400, detail=str(e))
#     except Exception as e:
#         traceback.print_exc()
#         raise HTTPException(
#             status_code=500, detail=f"Failed to score resume: {str(e)}"
#         )

@router.post("/from-db/{resume_id}", response_model=ScoreResponse)
async def score_saved_resume(
    resume_id: str,
    request: ScoreRequest = None,
):
    """Score a resume from the user's saved resumes in the database."""
    db = get_database()
    try:
        resume_doc = await db.resumes.find_one({"_id": resume_id})
        if not resume_doc:
            raise HTTPException(status_code=404, detail="Resume not found")

        builder_data = resume_doc.get("data", {})
        pi = builder_data.get("personalInfo", {})

        full_name = f"{pi.get('firstName', '')} {pi.get('lastName', '')}".strip()
        location = ", ".join(p for p in [pi.get("city", ""), pi.get("state", "")] if p)

        # --- FIX: Safely parse and flatten the skills ---
        skills_raw = builder_data.get("skills", {})
        all_skills = []

        def flatten_skills(data):
            """Recursively extract strings from lists and dicts."""
            extracted = []
            if isinstance(data, list):
                for item in data:
                    extracted.extend(flatten_skills(item))
            elif isinstance(data, dict):
                for val in data.values():
                    extracted.extend(flatten_skills(val))
            elif isinstance(data, str) and data.strip():
                extracted.append(data.strip())
            return extracted

        if isinstance(skills_raw, dict):
            all_skills.extend(flatten_skills(skills_raw.get("technical")))
            all_skills.extend(flatten_skills(skills_raw.get("soft")))
            all_skills.extend(flatten_skills(skills_raw.get("languages")))
        elif isinstance(skills_raw, list):
            all_skills = flatten_skills(skills_raw)
        # ------------------------------------------------

        resume_data = ResumeData(
            personal_info=PersonalInfo(
                full_name=full_name,
                email=pi.get("email", ""),
                phone=pi.get("phone", ""),
                location=location,
                linkedin=pi.get("linkedin", ""),
                portfolio=pi.get("website", ""),
                summary=builder_data.get("professionalSummary", ""),
            ),
            experience=[
                Experience(
                    company=e.get("company", ""),
                    position=e.get("position", ""),
                    start_date=e.get("startDate", ""),
                    end_date=e.get("endDate", ""),
                    description=e.get("description", ""),
                )
                for e in builder_data.get("workExperience", [])
            ],
            education=[
                Education(
                    institution=e.get("institution", ""),
                    degree=e.get("degree", ""),
                    field_of_study=e.get("fieldOfStudy", ""),
                    start_date=e.get("startDate", ""),
                    end_date=e.get("endDate", ""),
                )
                for e in builder_data.get("education", [])
            ],
            skills=all_skills,
            projects=[
                Project(
                    name=p.get("name", ""),
                    description=p.get("description", ""),
                    technologies=p.get("technologies", []),
                )
                for p in builder_data.get("projects", [])
            ],
            certifications=[
                Certification(name=c) if isinstance(c, str) else Certification(name=c.get("name", ""))
                for c in builder_data.get("certificate", [])
            ],
        )

        jd = request.job_description if request else None

        result = await score_resume_data(
            user_id=resume_doc.get("user_id", "unknown"),
            resume_data=resume_data,
            resume_id=resume_id,
            job_description=jd,
        )
        return result
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500, detail=f"Failed to score resume: {str(e)}"
        )

@router.post("/parse-for-scoring")
async def parse_resume_for_scoring(
    file: UploadFile = File(...),
):
    """Parse a resume file and return structured data (for autofill after scoring)."""
    try:
        contents = await file.read()
        text = extract_text_from_file(contents, file.filename)
        parsed = await parse_resume_text(text)
        return {"data": parsed, "raw_text": text}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
