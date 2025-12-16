# ROS 2 Code Examples Validation

This document outlines the process for validating the ROS 2 code examples provided in the Physical AI & Humanoid Robotics book.

## Prerequisites

To validate these examples, you'll need:

1. **ROS 2 Installation**:
   - Install ROS 2 Humble Hawksbill (recommended LTS version) or ROS 2 Iron Irwini
   - Follow the official installation guide: https://docs.ros.org/en/humble/Installation.html

2. **Python Environment**:
   - Python 3.8-3.11 (depending on your ROS 2 version)
   - pip for installing Python packages

3. **Workspace Setup**:
   ```bash
   mkdir -p ~/ros2_ws/src
   cd ~/ros2_ws
   colcon build
   source install/setup.bash
   ```

## Validation Steps

### 1. Basic Node Example

**File**: `website/docs/module-1-ros2/fundamentals.md`

**Validation Commands**:
```bash
# Create a new package
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python minimal_publisher
cd minimal_publisher/minimal_publisher

# Create the node file with the example code
# Then run:
cd ~/ros2_ws
colcon build --packages-select minimal_publisher
source install/setup.bash
ros2 run minimal_publisher minimal_publisher
```

**Expected Output**: Should see "Publishing: 'Hello World: X'" messages in the terminal.

### 2. Complex Node with Parameters

**File**: `website/docs/module-1-ros2/fundamentals.md`

**Validation Commands**:
```bash
# Create a new package
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python complex_node
cd complex_node/complex_node

# Create the node file with the example code
# Then run with parameters:
cd ~/ros2_ws
colcon build --packages-select complex_node
source install/setup.bash
ros2 run complex_node complex_node --ros-args -p robot_name:=test_robot -p publish_rate:=2.0
```

**Expected Output**: Should see parameter values used and messages published at the specified rate.

### 3. Publisher Example

**File**: `website/docs/module-1-ros2/rclpy-integration.md`

**Validation Commands**:
```bash
# Create publisher and subscriber terminals
# Terminal 1:
ros2 run your_package publisher_example

# Terminal 2:
ros2 run your_package subscriber_example
```

**Expected Output**: Subscriber should receive and display messages published by the publisher.

### 4. Advanced Publisher/Subscriber

**File**: `website/docs/module-1-ros2/rclpy-integration.md`

**Validation Commands**:
```bash
# Terminal 1:
ros2 run your_package advanced_publisher

# Terminal 2:
ros2 run your_package advanced_subscriber
```

**Expected Output**: Advanced subscriber should receive multiple message types and display appropriate information.

### 5. Service Server/Client

**File**: `website/docs/module-1-ros2/rclpy-integration.md`

**Validation Commands**:
```bash
# Terminal 1:
ros2 run your_package add_two_ints_service

# Terminal 2:
ros2 run your_package add_two_ints_client
```

**Expected Output**: Client should call the service and receive the sum of the two numbers.

### 6. URDF Validation

**File**: `website/docs/module-1-ros2/urdf-modeling.md`

**Validation Commands**:
```bash
# Validate URDF syntax
check_urdf /path/to/your/robot.urdf

# Visualize in Rviz2
ros2 run rviz2 rviz2

# Then add RobotModel display and set the URDF file
```

**Expected Output**: URDF should load without errors and display properly in Rviz2.

## Common Validation Issues and Solutions

1. **Import Errors**: Ensure ROS 2 environment is sourced (`source /opt/ros/humble/setup.bash`)

2. **Package Not Found**: Make sure to run `colcon build` and source the workspace

3. **Permission Issues**: Check that your Python files are executable

4. **Parameter Declaration Errors**: Ensure parameters are declared before use

## Testing Best Practices

1. Always test nodes in isolation first
2. Use `ros2 topic echo` and `ros2 service call` for manual testing
3. Check logs with `ros2 param list` and `ros2 node info`
4. Use `rqt_graph` to visualize the node graph
5. Test error handling and shutdown procedures

## Automated Testing

For comprehensive validation, create test files using `pytest`:

```python
import pytest
import rclpy
from your_package.your_node import YourNode

def test_node_creation():
    rclpy.init()
    node = YourNode()
    assert node is not None
    rclpy.shutdown()
```

## Validation Checklist

- [ ] All nodes initialize without errors
- [ ] Publishers and subscribers communicate correctly
- [ ] Services respond appropriately
- [ ] Parameters are handled properly
- [ ] Nodes shut down cleanly
- [ ] Error conditions are handled gracefully
- [ ] URDF files are syntactically correct
- [ ] All examples follow ROS 2 best practices