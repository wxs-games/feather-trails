using UnityEngine;

namespace CasualPrototype.Combat
{
    /// <summary>
    /// 战斗层全局事件（静态、无状态），用于跨系统解耦。
    /// 例：EnemyAI 的弹幕检测到"擦弹"后抛出位置，玩家侧的 DodgeCounter 订阅并触发反击。
    /// 事件在 OnEnable/OnDisable 成对订阅，避免对象销毁后残留引用。
    /// </summary>
    public static class CombatEvents
    {
        /// <summary>弹幕擦过目标但未命中时触发，参数为擦弹发生位置。</summary>
        public static event System.Action<Vector3> NearMissDetected;
        public static event System.Action<Vector3> CoconutLanded;

        public static void RaiseCoconutLanded(Vector3 position) => CoconutLanded?.Invoke(position);

        /// <summary>由弹幕侧调用。无订阅者时为空操作。</summary>
        public static void RaiseNearMiss(Vector3 position)
        {
            var handler = NearMissDetected;
            if (handler != null)
            {
                handler(position);
            }
        }
    }
}
