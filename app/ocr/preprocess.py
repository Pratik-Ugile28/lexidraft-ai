
import cv2
import os


def preprocess_image(image_path):
    image = cv2.imread(image_path)

    if image is None:
        raise FileNotFoundError(f"Unable to load image: {image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    denoised = cv2.GaussianBlur(gray, (5, 5), 0)

    sharpen_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    sharpened = cv2.filter2D(denoised, -1, sharpen_kernel)

    processed = cv2.adaptiveThreshold(
        sharpened,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,
        2
    )

    output_dir = os.path.dirname(image_path)
    output_name = os.path.basename(image_path).replace(".png", "_processed.png")
    output_path = os.path.join(output_dir, output_name)

    cv2.imwrite(output_path, processed)

    return output_path
