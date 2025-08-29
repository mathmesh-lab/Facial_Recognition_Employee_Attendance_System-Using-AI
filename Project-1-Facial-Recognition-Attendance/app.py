import argparse, pickle, cv2, numpy as np
from pathlib import Path
import face_recognition
from helpers import init_db, write_event, Cooldown

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--enc", default="models/encodings.pkl")
    ap.add_argument("--video", default="", help="Path to a video file. Empty = webcam.")
    ap.add_argument("--width", type=int, default=800, help="Resize width for speed.")
    ap.add_argument("--tolerance", type=float, default=0.5, help="Lower = stricter match.")
    ap.add_argument("--cooldown", type=int, default=300, help="Seconds between repeat marks for the same person.")
    ap.add_argument("--authorized", default="", help="Optional comma-separated allowlist of names.")
    args = ap.parse_args()

    if not Path(args.enc).exists():
        print("Encodings not found. Run: python encode_faces.py")
        return

    data = pickle.load(open(args.enc, "rb"))
    known_enc = np.array(data.get("encodings", []))
    known_names = np.array(data.get("names", []))

    allow = set([n.strip() for n in args.authorized.split(",") if n.strip()]) if args.authorized else set(known_names.tolist())

    src = 0 if args.video == "" else args.video
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        print(f"Cannot open source: {src}")
        return

    conn = init_db()
    cd = Cooldown(args.cooldown)

    print("Press 'q' to quit.")
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        h, w = frame.shape[:2]
        scale = args.width / max(1, w)
        if scale != 1.0:
            frame = cv2.resize(frame, (int(w*scale), int(h*scale)))
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        boxes = face_recognition.face_locations(rgb, model="hog")
        encs = face_recognition.face_encodings(rgb, boxes)
        for (top, right, bottom, left), enc in zip(boxes, encs):
            if len(known_enc) == 0:
                continue
            dists = face_recognition.face_distance(known_enc, enc)
            idx = int(np.argmin(dists))
            name = known_names[idx]
            match = (dists[idx] <= args.tolerance) and (name in allow)

            color = (0, 200, 0) if match else (0, 0, 200)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            label = f"{name} ({dists[idx]:.2f})" if match else "Unknown"
            cv2.putText(frame, label, (left, top-8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            if match and cd.ok(str(name)):
                write_event(conn, str(name), str(src))

        cv2.imshow("Attendance", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
