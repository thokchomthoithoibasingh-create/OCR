import os
import sys
from tkinter import Tk, filedialog

os.environ["FLAGS_enable_pir_api"] = "0"
os.environ["FLAGS_enable_pir_in_executor"] = "0"
os.environ["FLAGS_use_mkldnn"] = "0"

from paddleocr import PaddleOCR
import pypdfium2 as pdfium

# Initialize OCR model

ocr = PaddleOCR(
use_doc_orientation_classify=False,
use_doc_unwarping=False,
use_textline_orientation=False,
lang='en'
)

IMAGE_EXTENSIONS = (
'.jpg', '.jpeg', '.png',
'.bmp', '.tiff', '.webp'
)

OUTPUT_DIR = "output"


def choose_input_file():
    root = Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    file_path = filedialog.askopenfilename(
        title="Select an image or PDF file",
        filetypes=[
            ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.webp"),
            ("PDF files", "*.pdf"),
            ("All files", "*.*"),
        ],
    )

    root.destroy()
    return file_path

def extract_text_from_image(image_path):
    result = ocr.ocr(image_path)


    extracted_text = []

    for line in result:
        for word_info in line:
            text = word_info[1][0]
            confidence = word_info[1][1]

            extracted_text.append(
            f"{text} (Confidence: {confidence:.2f})"
            )

    return "\n".join(extracted_text)


def extract_text_from_pdf(pdf_path):
    complete_text = []

    document = pdfium.PdfDocument(pdf_path)

    for page_number, page in enumerate(document, start=1):
        temp_image = f"temp_page_{page_number}.jpg"
        try:
            bitmap = page.render(scale=2.0)
            pil_image = bitmap.to_pil()
            pil_image.save(temp_image, "JPEG")
            page_text = extract_text_from_image(temp_image)

            complete_text.append(
                f"\n========== PAGE {page_number} ==========\n"
            )
            complete_text.append(page_text)
        finally:
            if os.path.exists(temp_image):
                os.remove(temp_image)

    return "\n".join(complete_text)


def save_text(text, input_file):
    os.makedirs(OUTPUT_DIR, exist_ok=True)


    filename = os.path.splitext(
        os.path.basename(input_file)
    )[0]

    output_file = os.path.join(
        OUTPUT_DIR,
        filename + ".txt"
    )

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(text)

    return output_file


def main():
    print("=" * 40)
    print(" AI-Powered OCR using PaddleOCR ")
    print("=" * 40)

    file_path = choose_input_file()

    if not file_path:
        print("No file selected.")
        return

    if not os.path.exists(file_path):
        print("Error: File not found.")
        return

    extension = os.path.splitext(
        file_path
    )[1].lower()

    try:
        if extension in IMAGE_EXTENSIONS:
            print("\nImage detected...")
            text = extract_text_from_image(file_path)
        elif extension == ".pdf":
            print("\nPDF detected...")
            text = extract_text_from_pdf(file_path)
        else:
            print("Unsupported file format.")
            sys.exit(1)

        print("\nExtracted Text:\n")
        print(text)

        output_file = save_text(text, file_path)

        print(f"\nText saved successfully to:\n{output_file}")
    except Exception as e:
        print(f"\nError occurred: {e}")


if __name__ == "__main__":
    main()