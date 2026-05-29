#!/usr/bin/python2
#coding=utf-8


import rospy
import actionlib
import move_base_msgs.msg as move_base_msgs
import yaml
import geometry_msgs.msg as geometry_msgs
from std_msgs.msg import Int32



class routeMachine(object):

    def __init__(self):
        # with open(filename, 'r') as f:
        self._waypoints = rospy.get_param("waypoints", [[]])
        print(len(self._waypoints))
        action_name = 'move_base'
        # 创建一个SimpleActionClient
        self.ac_move_base = actionlib.SimpleActionClient(action_name, move_base_msgs.MoveBaseAction) 
        rospy.loginfo('Wait for %s server' % action_name)
        # self.ac_move_base.wait_for_server()
        if not self.ac_move_base.wait_for_server(rospy.Duration(10)):
            rospy.logerr("Move_base server not available after 10s")
            rospy.signal_shutdown("Server timeout")
        self.count = 0
        # self.pub1 = rospy.Publisher('/read_array', Int32, queue_size=10)
        self.pub2 = rospy.Publisher('/arm_cmd', Int32, queue_size=10)
        self.arm_cmd_msg = Int32()
        # 机械臂伸直
        self.arm_cmd_msg.data = 2
        self.pub2.publish(self.arm_cmd_msg)
        rospy.sleep(2.0)

        self.next_dest = None
        self.point_stay_time = rospy.get_param("route_point_stay_time", 5)
        self.arm_move_time = rospy.get_param("arm_move_time", 3)
        # self.move_arm = 0
        self.frame_id = rospy.get_param("frame_id", "map")
    
# def move_to_next(self):
#     self.get_next_destination()
#     if not self.next_dest:
#         rospy.loginfo("Finishing Route")
#         return True  # ✅ 路由结束

#     max_retry = 2

#     for attempt in range(max_retry + 1):
#         goal = self.create_move_base_goal()
#         self.ac_move_base.send_goal(goal)
#         self.ac_move_base.wait_for_result()

#         state = self.ac_move_base.get_state()
#         if state == actionlib.GoalStatus.SUCCEEDED:
#             rospy.loginfo(
#                 "Succeeded: point %d (attempt %d)", self.count, attempt + 1
#             )
#             if self.next_dest[-1] == 1:
#                 self.move_arm()
#             return False  # ✅ 成功，继续下一个点

#         else:
#             rospy.logwarn(
#                 "Failed point %d, attempt %d/%d",
#                 self.count, attempt + 1, max_retry + 1
#             )

#             if attempt < max_retry:
#                 rospy.sleep(1.0)
#             else:
#                 rospy.logwarn

    def move_to_next(self):
        self.get_next_destination()
        if not self.next_dest:
            rospy.loginfo("Finishing Route")
            return False
        # self.move_arm = self.next_dest['move_arm']
        # 把文件读取的目标点信息转换成move_base的goal的格式：
        goal = self.create_move_base_goal()
        # rospy.loginfo("----Move to point %s" % self.next_dest['name'])
        self.ac_move_base.send_goal(goal)
        self.ac_move_base.wait_for_result()
        result = self.ac_move_base.get_result()
        rospy.loginfo("Result : %s" % result)
        if self.ac_move_base.get_state() == actionlib.GoalStatus.SUCCEEDED:
            rospy.loginfo("result: succeeded---")
            rospy.loginfo("----moved to point %d" % self.count)
            if self.next_dest[-1] == 1:
                self.move_arm()
            
        else:
            rospy.loginfo("result: failed---")
            return True
        return False

    def get_next_destination(self):
        if self.count < len(self._waypoints):
            self.next_dest = self._waypoints[self.count]
            self.count += 1
            rospy.loginfo("----")
        else:
            self.next_dest = None

    def spin(self):
        rospy.sleep(1.0)
        finished = False
        while not rospy.is_shutdown() and not finished:
            finished = self.move_to_next()
            

    def move_arm(self):
         # 发布消息，机械臂向前转动
         self.arm_cmd_msg.data = 3
         # self.pub2.publish(self.arm_cmd_msg)
         if self.pub2.get_num_connections() > 0:
             self.pub2.publish(self.arm_cmd_msg)
         else:
             rospy.logwarn("No subscribers on /arm_cmd")
         rospy.sleep(self.arm_move_time)
         # 发布消息，机械臂回到原位
         self.arm_cmd_msg.data = 2
         # self.pub2.publish(self.arm_cmd_msg)
         if self.pub2.get_num_connections() > 0:
             self.pub2.publish(self.arm_cmd_msg)
         else:
             rospy.logwarn("No subscribers on /arm_cmd")
         rospy.sleep(self.arm_move_time)
         rospy.sleep(self.point_stay_time)

    def create_geo_pose(self):
        pose = geometry_msgs.Pose()
        pose.position.x = self.next_dest[0]
        pose.position.y = self.next_dest[1]
        pose.position.z = self.next_dest[2]
        pose.orientation.x = self.next_dest[3]
        pose.orientation.y = self.next_dest[4]
        pose.orientation.z = self.next_dest[5]
        pose.orientation.w = self.next_dest[6]
        return pose

    def create_move_base_goal(self):
        target = geometry_msgs.PoseStamped()
        target.header.frame_id = self.frame_id
        target.header.stamp = rospy.Time.now()
        target.pose = self.create_geo_pose()
        # goal = move_base_msgs.MoveBaseGoal(target)
        goal = move_base_msgs.MoveBaseGoal()
        goal.target_pose = target # 假设target是PoseStamped类型
        return goal

if __name__ == '__main__':
    rospy.init_node('route')
    # 使用了ros的get_param读取文件名
    # filename = rospy.get_param('~filename')
    m = routeMachine()
    rospy.loginfo('Initialized')
    try:
        m.spin()
    except rospy.ROSInterruptException:
        pass
    rospy.loginfo('navigation end')



