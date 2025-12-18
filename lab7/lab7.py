import cv2
import pytesseract
import difflib
import os

def calculate_accuracy(pred, true):
    """Calculates the similarity ratio between recognized text and ground truth[cite: 48, 50]."""
    return difflib.SequenceMatcher(None, pred.strip(), true.strip()).ratio()


def preprocess_image(image_path):
    """Applies grayscale and thresholding to improve OCR accuracy[cite: 31, 33, 34]."""
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Could not find image {image_path}")
        return None

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY_INV)

    return thresh


def run_lab_experiment(image_files, gt_files):
    results = []

    for img_file, gt_file in zip(image_files, gt_files):
        processed_img = preprocess_image(img_file)
        if processed_img is None: continue

        recognized_text = pytesseract.image_to_string(processed_img, lang='eng')

        if os.path.exists(gt_file):
            with open(gt_file, 'r', encoding='utf-8') as f:
                ground_truth = f.read()
        else:
            ground_truth = ""
            print(f"Warning: Ground truth file {gt_file} missing.")

        acc = calculate_accuracy(recognized_text, ground_truth)
        results.append({
            "Image": img_file,
            "Recognized": recognized_text.strip(),
            "Truth": ground_truth.strip(),
            "Accuracy": acc * 100
        })

    return results


if __name__ == "__main__":
    images = ['handwritten1.jpg', 'handwritten2.png', 'handwritten3.png']
    ground_truths = ['handwritten1_gt.txt', 'handwritten2_gt.txt', 'handwritten3_gt.txt']

    final_results = run_lab_experiment(images, ground_truths)

    print(f"{'Image':<20} | {'Accuracy (%)':<15}")
    print("-" * 40)
    for res in final_results:
        print(f"{res['Image']:<20} | {res['Accuracy']:.2f}%")