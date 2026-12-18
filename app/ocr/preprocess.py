
import cv2
import os


def preprocess_image(image_path):
    image = cv2.imread(image_path)

    if image is None:
        raise FileNotFoundError(f"Unable to load image: {image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Light denoising + mild unsharp mask without CLAHE so faint watermarks are not amplified
    denoised = cv2.GaussianBlur(gray, (3, 3), 0)
    processed = cv2.addWeighted(gray, 1.3, denoised, -0.3, 0)

    output_dir = os.path.dirname(image_path)
    stem, _ = os.path.splitext(os.path.basename(image_path))
    output_path = os.path.join(output_dir, f"{stem}_processed.png")

    cv2.imwrite(output_path, processed)

    return output_path
