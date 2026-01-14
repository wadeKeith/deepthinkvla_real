# Installation


```bash
conda create -n deepthinkvla python=3.10 -y

conda activate deepthinkvla

pip install -r src/deepthinkvla_ros/requirements.txt

modelscope download keithyc/robotwin_cot --local_dir keithyc/deepthinkvla_robotwin_cot --repo-type model

pip3 install python-can

pip3 install piper_sdk

pip3 install rospkg

catkin_make

```


### 确定机械臂can口并拉起

```bash
cd src/Piper_ros

bash find_all_can_port.sh

# 修改 EXPECTED_CAN_COUNT=3 和
# USB_PORTS["1-13:1.0"]="left_piper:1000000"
    # USB_PORTS["1-12:1.0"]="right_piper:1000000"
    # USB_PORTS["1-2:1.0"]="can0:500000"
bash can_config.sh


source devel/setup.bash

roslaunch piper start_double_piper.launch

# 修改multi camera.launch
# <arg name="camera1_serila_number" default="CC1T35300CX"/>
    # <arg name="camera2_serila_number" default="CC1T3530095"/>
    # <arg name="camera3_serila_number" default="CC1T3530089"/> 
roslaunch astra_camera multi_camera.launch

```