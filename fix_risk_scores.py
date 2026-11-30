import sqlite3
import struct

DATABASE_PATH = "database/credit_risk.db"


def convert_binary_scores():
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.cursor()

        # Check the risk score and probability columns.
        for column in ("risk_score", "default_probability"):
            cursor.execute(
                f"""
                SELECT assessment_id, {column}
                FROM credit_assessments
                WHERE typeof({column}) = 'blob'
                """
            )

            records = cursor.fetchall()

            for assessment_id, value in records:
                if len(value) != 4:
                    print(
                        f"Skipping assessment {assessment_id}: "
                        f"unexpected binary length in {column}."
                    )
                    continue

                # Decode a 4-byte little-endian floating-point value.
                number = struct.unpack("<f", value)[0]

                cursor.execute(
                    f"""
                    UPDATE credit_assessments
                    SET {column} = ?
                    WHERE assessment_id = ?
                    """,
                    (number, assessment_id),
                )

                print(
                    f"Assessment {assessment_id}: "
                    f"{column} converted to {number:.2f}"
                )

        connection.commit()
        print("\nConversion completed.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    convert_binary_scores()

