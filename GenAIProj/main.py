from fastapi import FastAPI
from models.scheme import WageComparison, QuestionRequest
from engine.compliance_engine import run_compliance
from engine.impact_engine import analyze_impact
from engine.calculation_engine import calculate_pf_wage, calculate_pf
from ai.qa_engine import ask_question

app = FastAPI(title="AI Wage Compliance & QA")

@app.get("/")
def home():
    return {"message": "AI Wage Compliance API Running"}

# @app.post("/check-compliance")
# def check_compliance(data: WageComparison):
#     issues = run_compliance(data.new)
#     impact = analyze_impact(data.old, data.new)
#     pf_wage = calculate_pf_wage(data.new.basic, data.new.da, data.new.gross)
#     expected_pf = calculate_pf(pf_wage)
#     aiResp=generate_summary(data.service_name,issues,impact,data.old, data.new)

#     return {
#         "service": data.service_name,
#         "issues": issues,
#         "impact": impact,
#         "expected_pf": expected_pf,
#         "summary":aiResp
#     }

@app.post("/qa")
def qa_endpoint(request: QuestionRequest):
    answer = ask_question(request.question)
    return {"answer": answer}
    

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)