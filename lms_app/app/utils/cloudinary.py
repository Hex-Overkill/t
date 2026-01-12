import cloudinary
import cloudinary.uploader
import os

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET")
)

def upload_file(file, folder="", resource_type="image"):
    result = cloudinary.uploader.upload(
        file,
        folder=folder,
        resource_type=resource_type,
        upload_preset="testing"  # 👈 your preset name
    )
    return result.get("secure_url")
