
from pathlib import Path
import sys
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError


BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.db.session import SessionLocal
from app.models import (
    Participant,
    Configuration,
    Session,
    Product,
    Drink,
    Meal,
    MealFood,
    MealDrink,
)


def expect_violation(db, title, obj, constraint):
    try:
        with db.begin_nested():
            db.add(obj)
            db.flush()

    except IntegrityError as error:
        actual = getattr(
            getattr(error.orig, "diag", None),
            "constraint_name",
            None,
        )

        if actual != constraint:
            raise AssertionError(
                f"{title}: expected {constraint}, got {actual}"
            ) from error

        print(f"[PASS] {title}")
        return

    raise AssertionError(
        f"[FAIL] {title}: invalid data was accepted"
    )


def main():
    db = SessionLocal()

    try:
        # 1. Catalog verification

        products_count = db.scalar(
            select(func.count()).select_from(Product)
        )

        drinks_count = db.scalar(
            select(func.count()).select_from(Drink)
        )

        assert products_count == 64
        assert drinks_count == 11

        print("[PASS] Catalog record counts")

        products = db.scalars(
            select(Product).limit(2)
        ).all()

        drinks = db.scalars(
            select(Drink)
            .where(Drink.name != "No drink")
            .limit(2)
        ).all()

        assert len(products) == 2
        assert len(drinks) == 2

        # 2. Create valid test entities

        token = uuid4()

        participant_id = f"000{token.int}"

        participant = Participant(
            participant_id=participant_id,
            gender="female",
        )

        config = Configuration(
            name=f"database_test_{token.hex}",
            version=1,
            survey_url=None,
            config_data={"pages": []},
        )

        db.add_all([participant, config])
        db.flush()

        session = Session(
            participant_id=participant.participant_id,
            config_id=config.config_id,
            is_hungry=True,
        )

        db.add(session)
        db.flush()

        assert session.status == "in_progress"
        assert session.finished_at is None

        print("[PASS] Participant, configuration and session")

        meal = Meal(
            session_id=session.session_id,
            stage_number=1,
            meal_type="breakfast",
            actor="self",
            food_status="selected",
            drink_status="selected",
            shown_at=session.started_at,
            submitted_at=session.started_at,
        )

        db.add(meal)
        db.flush()

        db.add_all([
            MealFood(
                meal_id=meal.meal_id,
                product_id=products[0].product_id,
                percentage=40,
            ),
            MealDrink(
                meal_id=meal.meal_id,
                drink_id=drinks[0].drink_id,
                percentage=70,
            ),
        ])

        db.flush()

        print("[PASS] Valid meal, food and drink")

        # 3. Negative tests

        expect_violation(
            db,
            "Participant ID contains letters",
            Participant(
                participant_id=f"invalid_{token.hex}",
                gender="female",
            ),
            "ck_participants_id_digits",
        )

        expect_violation(
            db,
            "Invalid gender",
            Participant(
                participant_id=str(uuid4().int),
                gender="invalid",
            ),
            "ck_participants_gender",
        )

        expect_violation(
            db,
            "Duplicate configuration version",
            Configuration(
                name=config.name,
                version=1,
                config_data={},
            ),
            "uq_configurations_name_version",
        )

        expect_violation(
            db,
            "Invalid configuration version",
            Configuration(
                name=f"invalid_{token.hex}",
                version=0,
                config_data={},
            ),
            "ck_configurations_version",
        )

        expect_violation(
            db,
            "Invalid session status",
            Session(
                participant_id=participant_id,
                config_id=config.config_id,
                is_hungry=True,
                status="invalid",
            ),
            "ck_sessions_status",
        )

        expect_violation(
            db,
            "Completed session without finished_at",
            Session(
                participant_id=participant_id,
                config_id=config.config_id,
                is_hungry=True,
                status="completed",
            ),
            "ck_sessions_status_finished_at",
        )

        expect_violation(
            db,
            "Duplicate session stage",
            Meal(
                session_id=session.session_id,
                stage_number=1,
                meal_type="breakfast",
                actor="self",
                food_status="empty",
                drink_status="empty",
                shown_at=session.started_at,
                submitted_at=session.started_at,
            ),
            "uq_meals_session_stage",
        )

        expect_violation(
            db,
            "Food percentage exceeds 100",
            MealFood(
                meal_id=meal.meal_id,
                product_id=products[1].product_id,
                percentage=101,
            ),
            "ck_meal_food_percentage",
        )

        expect_violation(
            db,
            "Zero food percentage",
            MealFood(
                meal_id=meal.meal_id,
                product_id=products[1].product_id,
                percentage=0,
            ),
            "ck_meal_food_percentage",
        )

        expect_violation(
            db,
            "Second drink in the same meal",
            MealDrink(
                meal_id=meal.meal_id,
                drink_id=drinks[1].drink_id,
                percentage=20,
            ),
            "uq_meal_drinks_meal_id",
        )

        print("\nAll 13 database tests passed.")

    finally:
        db.rollback()
        db.close()

        print("Test transaction rolled back.")


if __name__ == "__main__":
    main()
