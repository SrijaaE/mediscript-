"""
MediScript AI - OCR Data Augmentation Engine
Domain-specific image augmentation pipeline for handwriting & prescription OCR robustness.
"""

import cv2
import numpy as np
import random
from dataclasses import dataclass
from typing import Tuple, Dict, Any, Optional


@dataclass
class AugmentationConfig:
    """Configuration parameters for data augmentation pipeline."""
    enable_rotation: bool = True
    max_rotation_deg: float = 5.0
    rotation_prob: float = 0.5

    enable_scaling: bool = True
    scale_range: Tuple[float, float] = (0.9, 1.1)
    scale_prob: float = 0.5

    enable_blur: bool = True
    max_blur_kernel: int = 3
    blur_prob: float = 0.4

    enable_brightness_contrast: bool = True
    brightness_delta: int = 25
    contrast_range: Tuple[float, float] = (0.8, 1.2)
    brightness_prob: float = 0.5

    enable_clahe: bool = True
    clahe_prob: float = 0.3

    enable_noise: bool = True
    noise_prob: float = 0.3

    enable_perspective: bool = True
    perspective_prob: float = 0.3


class PrescriptionAugmentor:
    """
    Applies realistic physical prescription distortions:
    skew, blur, noise, lighting variations, and contrast adjustments.
    """

    def __init__(self, config: Optional[AugmentationConfig] = None):
        self.config = config or AugmentationConfig()

    def rotate(self, img: np.ndarray, angle: float) -> np.ndarray:
        h, w = img.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        return cv2.warpAffine(img, M, (w, h), borderMode=cv2.BORDER_REPLICATE)

    def scale(self, img: np.ndarray, scale_factor: float) -> np.ndarray:
        h, w = img.shape[:2]
        new_w = max(1, int(w * scale_factor))
        new_h = max(1, int(h * scale_factor))
        resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        return cv2.resize(resized, (w, h), interpolation=cv2.INTER_LINEAR)

    def add_blur(self, img: np.ndarray, kernel_size: int) -> np.ndarray:
        kernel_size = max(1, kernel_size | 1) # Ensure odd integer
        return cv2.GaussianBlur(img, (kernel_size, kernel_size), 0)

    def adjust_brightness_contrast(self, img: np.ndarray, alpha: float, beta: int) -> np.ndarray:
        return cv2.convertScaleAbs(img, alpha=alpha, beta=beta)

    def apply_clahe(self, img: np.ndarray) -> np.ndarray:
        if len(img.shape) == 3:
            lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            cl = clahe.apply(l)
            limg = cv2.merge((cl, a, b))
            return cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)
        else:
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            return clahe.apply(img)

    def add_salt_pepper_noise(self, img: np.ndarray, prob: float = 0.01) -> np.ndarray:
        output = img.copy()
        num_salt = np.ceil(prob * img.size * 0.5)
        coords = [np.random.randint(0, i - 1, int(num_salt)) for i in img.shape[:2]]
        output[tuple(coords)] = 255

        num_pepper = np.ceil(prob * img.size * 0.5)
        coords = [np.random.randint(0, i - 1, int(num_pepper)) for i in img.shape[:2]]
        output[tuple(coords)] = 0
        return output

    def apply_perspective(self, img: np.ndarray, max_distortion: float = 0.05) -> np.ndarray:
        h, w = img.shape[:2]
        dx = int(w * max_distortion)
        dy = int(h * max_distortion)

        pts1 = np.float32([[0, 0], [w, 0], [0, h], [w, h]])
        pts2 = np.float32([
            [random.randint(0, dx), random.randint(0, dy)],
            [w - random.randint(0, dx), random.randint(0, dy)],
            [random.randint(0, dx), h - random.randint(0, dy)],
            [w - random.randint(0, dx), h - random.randint(0, dy)]
        ])

        M = cv2.getPerspectiveTransform(pts1, pts2)
        return cv2.warpPerspective(img, M, (w, h), borderMode=cv2.BORDER_REPLICATE)

    def augment(self, img: np.ndarray) -> np.ndarray:
        """
        Applies configured data augmentations stochastically to an input image.
        """
        if img is None or img.size == 0:
            return img

        augmented = img.copy()

        # 1. Rotation
        if self.config.enable_rotation and random.random() < self.config.rotation_prob:
            angle = random.uniform(-self.config.max_rotation_deg, self.config.max_rotation_deg)
            augmented = self.rotate(augmented, angle)

        # 2. Scaling
        if self.config.enable_scaling and random.random() < self.config.scale_prob:
            scale_factor = random.uniform(*self.config.scale_range)
            augmented = self.scale(augmented, scale_factor)

        # 3. Brightness / Contrast
        if self.config.enable_brightness_contrast and random.random() < self.config.brightness_prob:
            alpha = random.uniform(*self.config.contrast_range)
            beta = random.randint(-self.config.brightness_delta, self.config.brightness_delta)
            augmented = self.adjust_brightness_contrast(augmented, alpha, beta)

        # 4. CLAHE
        if self.config.enable_clahe and random.random() < self.config.clahe_prob:
            augmented = self.apply_clahe(augmented)

        # 5. Gaussian Blur
        if self.config.enable_blur and random.random() < self.config.blur_prob:
            augmented = self.add_blur(augmented, self.config.max_blur_kernel)

        # 6. Perspective Distortion
        if self.config.enable_perspective and random.random() < self.config.perspective_prob:
            augmented = self.apply_perspective(augmented)

        # 7. Salt & Pepper Noise
        if self.config.enable_noise and random.random() < self.config.noise_prob:
            augmented = self.add_salt_pepper_noise(augmented, prob=0.005)

        return augmented
