from pydantic import BaseModel, Field
from typing import List, Optional

class CaseTitle(BaseModel):
    title: str = Field(description="Title of the referenced case from document metadata. ")
    judgment_date: str = Field(description="Judgment date of the referenced case from document metadata.")

class LegalAnswer(BaseModel):
    title: Optional[CaseTitle] = Field(description="Case title with date if query refers to a specific case, else None.")
    answer: str = Field(description="Comprehensive, clear, and factually correct answer to the legal query.")
    references: Optional[List[CaseTitle]] = Field(description="List of similar or example case references, if relevant.")
