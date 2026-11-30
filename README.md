# Решение задания B1 отборочного этапа НТО профиля: Летающая робототехника

Команда: 
  Антропов Артём, Чепелев Владислав - НИУ ИТМО
  Копылов Дмитрий - НГУ
  Зарипов Арслан - НИЯУ МИФИ

# Установка и запуск симуляции

## 1. Перейти в каталог Clover

``` bash
cd ~/catkin_ws/src/clover/clover_simulation/
```

## 2. Создать каталог `simulation` и перейти в него

``` bash
mkdir simulation && cd simulation
```

## 3. Скачать проект

``` bash
git clone https://github.com/ArtemAITM/B1_LR_otbor.git .
```

## 4. Установить необходимые Python-библиотеки

``` bash
pip3 install "qrcode[pil]" opencv-contrib-python numpy
```

## 5. Сделать узел управления платформой исполняемым

``` bash
chmod +x MoveNode.py
```

## 6. Сгенерировать карту

``` bash
python3 gen_map.py
```

## 7. Сгенерировать мир с seed `32`

``` bash
python3 world_generator.py 32
```

## 8. Запустить симуляцию

``` bash
roslaunch base_launch.launch
```
