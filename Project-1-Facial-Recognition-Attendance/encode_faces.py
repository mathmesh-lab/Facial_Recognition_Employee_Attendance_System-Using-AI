import argparse, pickle
from pathlib import Path
import face_recognition
import cv2
import numpy as np

def collect_images(root):
    root = Path(root)
    items = []
    for person_dir in sorted(root.glob("*")):
        if person_dir.is_dir():
            person = person_dir.name
            for img_path in person_dir.glob("*.*"):
                items.append((person, img_path))
    return items

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--faces", default="data/known_faces", help="Folder with subfolders per person")
    ap.add_argument("--model", choices=["hog","cnn"], default="hog", help="Face detector backend")
    ap.add_argument("--out", default="models/encodings.pkl", help="Output path")
    args = ap.parse_args()

    items = collect_images(args.faces)
    if not items:
        print(f"No images found in {args.faces}. Add images under <faces>/<PersonName>/*.jpg")
        return

    encodings, names = [], []
    for name, img_path in items:
        image = face_recognition.load_image_file(str(img_path))
        locs = face_recognition.face_locations(image, model=args.model)
        if not locs:
            image_big = cv2.resize(image, (0,0), fx=1.25, fy=1.25)
            locs = face_recognition.face_locations(image_big, model=args.model)
        if not locs:
            print(f"[skip] no face detected: {img_path}")
            continue
        embeds = face_recognition.face_encodings(image, known_face_locations=locs)
        for emb in embeds:
            encodings.append(emb)
            names.append(name)

    Path("models").mkdir(parents=True, exist_ok=True)
    with open(args.out, "wb") as f:
        pickle.dump({"encodings": encodings, "names": names}, f)
    print(f"Saved {len(encodings)} encodings for {len(set(names))} people -> {args.out}")

if __name__ == "__main__":
    main()
