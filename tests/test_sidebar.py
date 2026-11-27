import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from components import sidebar
from database.database import Base
from database.models import Profile, User


class SidebarTests(unittest.TestCase):
    def test_sidebar_avatar_tracks_profile_photo_updates(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            first_photo = Path(temp_dir) / "first.png"
            second_photo = Path(temp_dir) / "second.png"
            Image.new("RGB", (160, 80), color=(200, 30, 30)).save(first_photo)
            Image.new("RGB", (160, 80), color=(30, 30, 200)).save(second_photo)

            engine = create_engine("sqlite://")
            Base.metadata.create_all(bind=engine)
            test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
            db = test_session()
            try:
                user = User(
                    full_name="Sidebar Test",
                    email="sidebar-test@example.com",
                    password_hash="test",
                )
                db.add(user)
                db.commit()
                profile = Profile(user_id=user.id, profile_photo=str(first_photo))
                db.add(profile)
                db.commit()
                user_id = user.id
            finally:
                db.close()

            try:
                with patch.object(sidebar, "SessionLocal", test_session):
                    first_avatar = sidebar._get_profile_avatar(user_id)
                    self.assertTrue(first_avatar.startswith("data:image/jpeg;base64,"))

                    db = test_session()
                    try:
                        db.query(Profile).filter(Profile.user_id == user_id).update(
                            {Profile.profile_photo: str(second_photo)}
                        )
                        db.commit()
                    finally:
                        db.close()

                    second_avatar = sidebar._get_profile_avatar(user_id)
                    self.assertNotEqual(first_avatar, second_avatar)
                    self.assertEqual(sidebar._get_profile_avatar(0), sidebar.DEFAULT_AVATAR)
            finally:
                engine.dispose()


if __name__ == "__main__":
    unittest.main()
