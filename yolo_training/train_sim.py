from ultralytics import YOLO

def main():
    # 1. Load the pre-trained Nano model (fastest for real-time rover vision)
    model = YOLO('yolov8n.pt')

    # 2. Train the model on your new synthetic dataset
    print("Starting training on RTX 4050...")
    results = model.train(
        data='data.yaml',      # Points to the file we just fixed
        epochs=300,            # 300 passes over the data
        imgsz=640,             # Standard YOLO image size
        batch=16,              # Number of images processed at once
        device=0,              # 0 tells YOLO to use your NVIDIA GPU
        name='simulated_farm'  # The folder name where your new weights will be saved
    )
    print("Training complete! Best weights saved.")

if __name__ == '__main__':
    # Windows requires this strict __main__ block for YOLO multiprocessing to work
    main()