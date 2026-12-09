# YOLO는 이미지나 영상 속 물체의 위치와 종류를 실시간으로 탐지하는 대표 딥러닝 객체 탐지 모델이다.
# 핵심 특징 
# 1) 단일 단계 처리 : 신경망에 한 번만 통과시켜 위치와 종류를 동시에 처리한다.
# 2) 빠른 속도
# 3) 기능 확장 : 객체 분할, 포즈 추정, 이미지 분류, 회전 객체 탐지 등 다양한 컴퓨터 비전 작업이 가능하다.

# 작동 원리
# 1) 입력 이미지를 격자 형태로 나눈다.
# 2) 각 격자 셀이 물체의 중심 위치, 경계 상자 좌표, 신뢰도, 클래스 확률을 예측한다.
# 3) 겹치는 박스 중 중복을 걸러내는 과정(NMS)을 거쳐 최종 탐지 결과를 만든다.

import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE' 

# pip install ultralytics opencv-python

import ultralytics
ultralytics.checks()

from ultralytics import YOLO

model = YOLO('yolo11n.pt')  # nano version(가벼움)
print(model.names, len(model.names))    # {0: 'person', 1: 'bicycle', 2: 'car', 3: 'motorcycle' ..., 79: 'toothbrush'}, 80
# 참고 : COCO dataset 사용 

print()
# 이미지 읽기
from PIL import Image
import matplotlib.pyplot as plt
import sys
import koreanize_matplotlib

image_path = './yolo_imgs/dog.jpg'

try:
    image = Image.open(image_path)
    plt.imshow(image)
    plt.axis('off')
    plt.title('이미지 보기')
    plt.show()

except Exception as e:
    print(f'에러:{e}')
    sys.exit()

# yolo 모델을 이용하여 객체 감지
import cv2
import numpy as np
import torch

try:
    # result = model(image)
    result = model(image, conf=0.25)    # 신뢰도 25% 이상이면 객체 감지
    # print('result : ', result)
    print('result : ', result[0].orig_shape)    # (183, 275)

except Exception as e:
    print(f'에러 : {e}')
    sys.exit()

# Pillow 이미지를 numpy 배열로 변환
image = np.array(image)
print('image shape : ', image.shape)   # (183, 275, 3)
print('image[:5, :5]의 픽셀값 : ', image[:5, :5])  # [[[ 70  61  30] ... 
print('image[0, 0]의 픽셀값 : ', image[0, 0])      # [70 61 30]

# 이미지 영역 자르기
# cropped = image[:100, :100]
# # print('cropped : ', cropped)
# plt.imshow(cropped)
# plt.axis('off')
# plt.show()

print('참고 : 모델 성능 지표 알아보기 ------------ ')
# IoU 계산 코드 : torchvision.ops.box.iou() 함수를 사용하면 간단하게 계산할 수 있다.
# 실제 정답 Bounding Box (직접 지정해야 함) : 좌표 형식 x1, y1, x2, y2
from torchvision.ops import box_iou

true_box = torch.tensor([[50, 40, 400, 350]], dtype=torch.float32)
pred_boxes = result[0].boxes.xyxy.cpu()   # YOLO 모델이 예측한 Bounding Box
iou = box_iou(true_box, pred_boxes)
print('IoU(Intersection over Union : 교집합 영역 / 합집합 영역) : ', iou)

# YOLO11 nano 모델의 mAP 확인 : model.val()를 이용해 모델 성능 평가
metrics = model.val(data='coco8.yaml')   # 검증 데이터 세트를 이용한 성능평가
print('Precision : ', metrics.box.mp)   # Mean Precision,          0.57046
print('Recall : ', metrics.box.mr)      # Mean Recall,             0.85
print('mAP@50 : ', metrics.box.map50)   # IoU 0.50 기준 mAP,        0.86059
print('mAP@75 : ', metrics.box.map75)   # IoU 0.75 기준 mAP,        0.696497
print('mAP%50:95 : ', metrics.box.map)  # IoU 0.50 ~ 0.95 기준 mAP, 0.63663
print('------------------------')

# 감지된 이미지에 박스 채우기
image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

dog_detected = False

for result in result:
    try:
        for box in result.boxes:    # 감지된 객체들의 바운딩 박스 리스트
            # print(box)
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            # print(x1, y1, x2, y2)
            
            label = result.names[int(box.cls[0])]   # 감지된 객체 클래스명 얻기
            print(label)    # dog
            print('box.conf[0] : ', box.conf[0])    # 0.8854, 0.5285
            confidence = box.conf[0].item()
            print('confidence : ', confidence)

            if label == 'dog' and confidence > 0.4:
                dog_detected = True

            # 박스 그리기
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            # 클래스, 신뢰도 텍스트 출력
            cv2.putText(image, f'{label}:{confidence:.2f}', (x1, y1 - 10),\
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
    except Exception as e:
        print(f'error processing results : {e}')

plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
plt.axis('off')
plt.show()

# 감지 결과 이미지 파일로 저장
cv2.imwrite('output.jpg', image)


