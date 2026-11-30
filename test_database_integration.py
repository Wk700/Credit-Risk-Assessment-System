from database.db import get_connection
from database.db_service import save_credit_assessment
from ml.services.risk_engine import assess_credit_risk


# Example German Credit dataset inputs.
# These are test values, not a real applicant's information.
applicant_data = {
    "duration_months": 12,
    "credit_amount": 2000.0,
    "installment_rate": 2,
    "residence_since": 2,
    "age": 30,
    "existing_credits": 1,
    "dependents": 1,
    "checking_account": "A11",
    "credit_history": "A34",
    "purpose": "A43",
    "savings_account": "A65",
    "employment_duration": "A73",
    "personal_status_sex": "A93",
    "other_debtors": "A101",
    "property": "A121",
    "other_installment_plans": "A143",
    "housing": "A152",
    "job": "A173",
    "telephone": "A191",
    "foreign_worker": "A201",
}


def main():
    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT user_id
            FROM users
            WHERE role = 'applicant'
            ORDER BY user_id
            LIMIT 1
            """
        ).fetchone()

        if user is None:
            print("No applicant account exists.")
            print("Register an applicant account before running this test.")
            return

        user_id = user["user_id"]

    finally:
        connection.close()

    # Run the model.
    assessment_result = assess_credit_risk(applicant_data)

    print("Model prediction generated successfully.")
    print("Prediction:", assessment_result["prediction"])
    print("Risk category:", assessment_result["risk_category"])
    print("SHAP factors:", len(assessment_result["key_factors"]))

    # Save the assessment.
    saved = save_credit_assessment(
        applicant_data,
        assessment_result,
        user_id,
    )

    print("\nDatabase save successful.")
    print("Application ID:", saved["application_id"])
    print("Assessment ID:", saved["assessment_id"])

    # Verify all related records.
    connection = get_connection()

    try:
        application_id = saved["application_id"]
        assessment_id = saved["assessment_id"]

        application = connection.execute(
            """
            SELECT application_id, user_id
            FROM loan_applications
            WHERE application_id = ?
            """,
            (application_id,),
        ).fetchone()

        features = connection.execute(
            """
            SELECT *
            FROM credit_application_features
            WHERE application_id = ?
            """,
            (application_id,),
        ).fetchone()

        assessment = connection.execute(
            """
            SELECT *
            FROM credit_assessments
            WHERE assessment_id = ?
            """,
            (assessment_id,),
        ).fetchone()

        explanations = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM assessment_explanations
            WHERE assessment_id = ?
            """,
            (assessment_id,),
        ).fetchone()

        assert application is not None
        assert features is not None
        assert assessment is not None
        assert explanations["total"] > 0

        print("\nVerification successful.")
        print("Application record: OK")
        print("Model features: OK")
        print("Assessment record: OK")
        print("SHAP explanations saved:", explanations["total"])

    finally:
        connection.close()


if __name__ == "__main__":
    main()