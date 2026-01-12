import cloudinary
import cloudinary.uploader
import os

cloudinary.config(
    cloud_name=os.getenv("dmmwsxp4h"),
    api_key=os.getenv("264547756213431"),
    api_secret=os.getenv("0pKeJHwRfIopMXu73LxLoxa9bHQ"),
    secure=True
)

def upload_file(file, folder):
    if not file:
        return None

    if not cloudinary.config().api_key:
        raise RuntimeError("❌ Cloudinary not configured")

    result = cloudinary.uploader.upload(
        file,
        folder=folder,
        resource_type="auto"
    )
    return result["secure_url"]
