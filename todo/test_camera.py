import cv2

cap = cv2.VideoCapture(0)  # 或改成 1, 2 尝试其他摄像头编号
if not cap.isOpened():
    print("❌ 摄像头未能打开，请检查设备。")
    exit()

while True:
    ret, frame = cap.read()
    print("摄像头状态：", ret, type(frame))
    if not ret or frame is None:
        print("❌ 无法读取画面。")
        break

    cv2.imshow("Camera Test", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
