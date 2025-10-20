import cv2
import mediapipe as mp
import numpy as np
import time

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True, max_num_faces=1)

# 虹膜关键点索引（左右眼）
LEFT_IRIS = [468, 469, 470, 471]
RIGHT_IRIS = [473, 474, 475, 476]

# Mediapipe眼睛关键点（用于EAR）
LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]

# ========== 参数区 ==========
blink_window = 1.25        # 眨眼计数窗口（秒）
blink_required = 3         # 窗口内眨眼次数
blink_cooldown = 0.25      # 单次眨眼最短间隔（秒）
min_closed_frames = 3      # 至少连续闭眼帧数才算一次眨眼
pause_time = 1.0           # 闭眼暂停时长（秒）
threshold_ratio = 0.78     # EAR降到基线的比例视为闭眼
iris_move_threshold = 15   # 眼动检测阈值（像素）
# ===========================

blink_times = []
state = "idle"
move_paused = False
last_direction = "center"
eye_ref_center = None
pause_start_time = None
ignore_next_blink = False   # ⬅️ 新增：恢复后跳过一次眨眼

# EAR动态基线
baseline_ear = None
ear_init_samples = []
ear_baseline_frames = 15  # 初始化采样帧数

# ---------- 工具函数 ----------
def euclidean_distance(p1, p2):
    return np.linalg.norm(np.array(p1) - np.array(p2))

def ear_single(lm, eye_idx, w, h):
    pts = [(lm[i].x * w, lm[i].y * h) for i in eye_idx]
    A = euclidean_distance(pts[1], pts[5])
    B = euclidean_distance(pts[2], pts[4])
    C = euclidean_distance(pts[0], pts[3])
    return (A + B) / (2.0 * C)

def get_iris_center(lm, iris_idx, w, h):
    pts = np.array([(lm[i].x * w, lm[i].y * h) for i in iris_idx])
    return np.mean(pts, axis=0)

def detect_relative_direction(ref, curr, threshold=15):
    dx = curr[0] - ref[0]
    dy = curr[1] - ref[1]
    if abs(dx) < threshold and abs(dy) < threshold:
        return "center"
    elif abs(dx) > abs(dy):
        return "left" if dx > 0 else "right"
    else:
        return "down" if dy > 0 else "up"

def prune_old_blinks(blinks, window):
    now = time.time()
    return [t for t in blinks if now - t <= window]

def try_process_blinks():
    global blink_times, state, eye_ref_center
    blink_times = prune_old_blinks(blink_times, blink_window)
    if len(blink_times) >= blink_required:
        blink_times = []
        if state == "idle":
            state = "move_mode"
            eye_ref_center = None
            print("🟢 在 1.25 秒内眨眼 3 次 → 进入移动模式")
        else:
            state = "idle"
            print("🔵 在 1.25 秒内眨眼 3 次 → 退出移动模式")

# ---------- 摄像头 ----------
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ 无法打开摄像头")
    exit()

closed_frames = 0
eye_was_closed = False

print("👁️ 初始化中，请自然睁眼保持约 2 秒...")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(frame_rgb)
    img_h, img_w = frame.shape[:2]

    if results.multi_face_landmarks:
        lm = results.multi_face_landmarks[0].landmark

        left_ear = ear_single(lm, LEFT_EYE, img_w, img_h)
        right_ear = ear_single(lm, RIGHT_EYE, img_w, img_h)
        ear = (left_ear + right_ear) / 2.0

        # ---------- 动态EAR基线初始化 ----------
        if baseline_ear is None:
            ear_init_samples.append(ear)
            if len(ear_init_samples) >= ear_baseline_frames:
                baseline_ear = np.mean(ear_init_samples)
                print(f"✅ EAR基线建立完成：{baseline_ear:.3f}")
            continue

        # ---------- 动态微调基线 ----------
        baseline_ear = baseline_ear * 0.995 + ear * 0.005

        # ---------- 方向预览 ----------
        direction_preview = "center"
        if state == "move_mode":
            left_iris = get_iris_center(lm, LEFT_IRIS, img_w, img_h)
            right_iris = get_iris_center(lm, RIGHT_IRIS, img_w, img_h)
            curr_eye_center = (left_iris + right_iris) / 2.0
            if eye_ref_center is not None:
                direction_preview = detect_relative_direction(eye_ref_center, curr_eye_center, iris_move_threshold)

        # ---------- 眨眼检测（忽略上看 & 忽略恢复后第一次） ----------
        if direction_preview != "up" and ear < baseline_ear * threshold_ratio:
            closed_frames += 1
            eye_was_closed = True
        else:
            if eye_was_closed and closed_frames >= min_closed_frames:
                if not ignore_next_blink:  # ⬅️ 跳过恢复后第1次眨眼
                    now = time.time()
                    if not blink_times or (now - blink_times[-1]) > blink_cooldown:
                        blink_times.append(now)
                        blink_times = prune_old_blinks(blink_times, blink_window)
                        print(f"👁️ 检测到眨眼（窗口内计数）：{len(blink_times)} 次")
                        try_process_blinks()
                else:
                    ignore_next_blink = False
            closed_frames = 0
            eye_was_closed = False

        # ---------- 移动模式 ----------
        if state == "move_mode":
            left_iris = get_iris_center(lm, LEFT_IRIS, img_w, img_h)
            right_iris = get_iris_center(lm, RIGHT_IRIS, img_w, img_h)
            curr_eye_center = (left_iris + right_iris) / 2.0

            if eye_ref_center is None:
                eye_ref_center = curr_eye_center.copy()
                print("🎯 已记录眼睛基准位置（进入移动模式）")
                time.sleep(0.15)
                continue

            # 闭眼1秒暂停移动
            if ear < baseline_ear * threshold_ratio:
                if pause_start_time is None:
                    pause_start_time = time.time()
                elif time.time() - pause_start_time > pause_time and not move_paused:
                    move_paused = True
                    print("⏸️ 闭眼 1 秒，暂停移动")
            else:
                if move_paused:
                    move_paused = False
                    ignore_next_blink = True   # ⬅️ 恢复后跳过一次眨眼
                    print("▶️ 恢复移动")
                pause_start_time = None

            if not move_paused:
                direction = detect_relative_direction(eye_ref_center, curr_eye_center, iris_move_threshold)
                if direction != last_direction and direction != "center":
                    print(f"➡️ 模拟鼠标移动方向：{direction}")
                    last_direction = direction

    # ---------- 视觉UI ----------
    if baseline_ear:
        cv2.putText(frame, f"EAR: {ear:.3f}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    cv2.putText(frame, f"State: {state}", (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
    if move_paused:
        cv2.putText(frame, "Paused", (20, 120),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)

    cv2.imshow("Eye Control (stable blink v3)", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
