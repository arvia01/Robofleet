FROM ros:jazzy-ros-base

RUN git clone --depth 1 --branch IsaacSim-6.2.0 \
    https://github.com/isaac-sim/IsaacSim-ros_workspaces.git /opt/isaac_ws

WORKDIR /opt/isaac_ws/jazzy_ws

# Remove RViz from the launch file: the container has no screen
RUN sed -i '/rviz_launch.py/,/<\/include>/d' \
    src/navigation/carter_navigation/launch/carter_navigation.launch.xml

RUN apt-get update && rosdep update && \
    rosdep install --from-paths src/navigation src/isaacsim_bringup \
      --ignore-src --rosdistro jazzy -y

RUN . /opt/ros/jazzy/setup.sh && \
    colcon build --packages-up-to carter_navigation

CMD ["bash", "-c", "source install/setup.bash && ros2 launch carter_navigation carter_navigation.launch.xml"]
