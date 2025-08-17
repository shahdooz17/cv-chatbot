import os
import re
from typing import List, Dict, Tuple
from collections import defaultdict
import logging
from cv_processor import CVProcessor

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JobMatcher:
    def __init__(self, cv_processor: CVProcessor):
        self.cv_processor = cv_processor
        
        # Define job categories and their key skills/keywords
        self.job_categories = {
            "fullstack": [
                "fullstack", "full-stack", "full stack", "react", "angular", "vue", 
                "node.js", "express", "django", "flask", "javascript", "typescript",
                "html", "css", "python", "java", "mongodb", "postgresql", "mysql",
                "restful", "api", "frontend", "backend", "web development"
            ],
            "frontend": [
                "frontend", "front-end", "front end", "react", "angular", "vue", 
                "javascript", "typescript", "html", "css", "sass", "less", 
                "webpack", "babel", "responsive", "ui", "ux", "web design"
            ],
            "backend": [
                "backend", "back-end", "back end", "server", "api", "restful",
                "python", "java", "node.js", "django", "flask", "spring", 
                "database", "sql", "mongodb", "postgresql", "mysql", "microservices"
            ],
            "data scientist": [
                "data scientist", "data science", "machine learning", "ml", "ai",
                "python", "r", "pandas", "numpy", "scikit-learn", "tensorflow",
                "keras", "statistics", "analytics", "visualization", "tableau"
            ],
            "devops": [
                "devops", "dev ops", "docker", "kubernetes", "aws", "azure", "gcp",
                "ci/cd", "jenkins", "git", "terraform", "ansible", "monitoring"
            ]
        }
    
    def extract_skills_from_text(self, text: str) -> List[str]:
        """Extract skills and keywords from text."""
        text_lower = text.lower()
        found_skills = []
        
        # Look for all job-related keywords
        all_keywords = set()
        for category_skills in self.job_categories.values():
            all_keywords.update(category_skills)
        
        for keyword in all_keywords:
            if keyword in text_lower:
                found_skills.append(keyword)
        
        return found_skills
    
    def calculate_job_match_score(self, candidate_text: str, job_description: str) -> float:
        """Calculate match score between candidate and job description."""
        candidate_skills = set(self.extract_skills_from_text(candidate_text))
        job_skills = set(self.extract_skills_from_text(job_description))
        
        if not job_skills:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = len(candidate_skills.intersection(job_skills))
        union = len(candidate_skills.union(job_skills))
        
        if union == 0:
            return 0.0
        
        jaccard_score = intersection / union
        
        # Boost score based on direct keyword matches
        direct_matches = sum(1 for skill in job_skills if skill in candidate_text.lower())
        boost = min(direct_matches * 0.1, 0.5)  # Max boost of 0.5
        
        final_score = min(jaccard_score + boost, 1.0)
        return final_score
    
    def get_candidate_experience_years(self, candidate_text: str) -> int:
        """Extract years of experience from candidate text."""
        # Look for patterns like "5+ years", "3 years", "5-7 years"
        patterns = [
            r'(\d+)\+?\s*years?\s*of\s*experience',
            r'(\d+)\s*years?\s*experience',
            r'(\d+)\+\s*years?',
            r'(\d+)-\d+\s*years?'
        ]
        
        text_lower = candidate_text.lower()
        max_years = 0
        
        for pattern in patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                try:
                    years = int(match)
                    max_years = max(max_years, years)
                except ValueError:
                    continue
        
        return max_years
    
    def rank_candidates_for_job(self, job_description: str, n_results: int = 10) -> List[Dict]:
        """Rank candidates for a specific job description."""
        logger.info(f"Ranking candidates for job: {job_description[:100]}...")
        
        # Search for relevant CV chunks
        search_results = self.cv_processor.search_cvs(job_description, n_results=n_results * 2)
        
        # Group results by candidate
        candidate_data = defaultdict(list)
        for result in search_results:
            candidate_name = result["metadata"]["candidate_name"]
            candidate_data[candidate_name].append(result)
        
        # Calculate scores for each candidate
        candidate_scores = []
        
        for candidate_name, results in candidate_data.items():
            # Combine all text chunks for this candidate
            combined_text = " ".join([result["document"] for result in results])
            
            # Calculate match score
            match_score = self.calculate_job_match_score(combined_text, job_description)
            
            # Get experience years
            experience_years = self.get_candidate_experience_years(combined_text)
            
            # Calculate final score (weighted combination)
            # 70% match score, 30% experience (normalized to 0-1)
            experience_score = min(experience_years / 10.0, 1.0)  # Normalize to 0-1, max 10 years
            final_score = (match_score * 0.7) + (experience_score * 0.3)
            
            candidate_scores.append({
                "candidate_name": candidate_name,
                "match_score": match_score,
                "experience_years": experience_years,
                "final_score": final_score,
                "combined_text": combined_text[:500] + "..." if len(combined_text) > 500 else combined_text
            })
        
        # Sort by final score (descending)
        candidate_scores.sort(key=lambda x: x["final_score"], reverse=True)
        
        # Return top n_results
        return candidate_scores[:n_results]
    
    def generate_ranking_response(self, job_description: str, n_results: int = 5) -> str:
        """Generate a formatted response with candidate rankings."""
        ranked_candidates = self.rank_candidates_for_job(job_description, n_results)
        
        if not ranked_candidates:
            return "No suitable candidates found for this job description."
        
        response = f"Top candidates for: {job_description}\n\n"
        
        for i, candidate in enumerate(ranked_candidates, 1):
            score_out_of_10 = round(candidate["final_score"] * 10, 1)
            response += f"{i}. {candidate["candidate_name"]} ({score_out_of_10}/10)\n"
            response += f"   Match Score: {candidate["match_score"]:.2f}\n"
            response += f"   Experience: {candidate["experience_years"]} years\n"
            response += f"   Preview: {candidate["combined_text"][:150]}...\n\n"
        
        return response

if __name__ == "__main__":
    # Test the job matcher
    processor = CVProcessor()
    matcher = JobMatcher(processor)
    
    # Test with different job descriptions
    test_jobs = [
        "Looking for a fullstack developer with React and Node.js experience",
        "Need a data scientist with Python and machine learning skills",
        "Seeking a frontend developer with React and JavaScript expertise"
    ]
    
    for job in test_jobs:
        print(f"\n{'='*60}")
        print(matcher.generate_ranking_response(job, n_results=3))
        print(f"{'='*60}")

