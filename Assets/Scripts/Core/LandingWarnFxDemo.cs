using UnityEngine;

namespace CasualPrototype.Core
{
    /// <summary>
    /// 落点预警演示控制器：按 R-AI-002 的节奏（每 3 秒）周期性触发预警圈，
    /// 也可按空格手动触发。仅用于美术预览场景；战斗接入时由敌人 AI 直接调用 LandingWarnFxView。
    /// </summary>
    public sealed class LandingWarnFxDemo : MonoBehaviour
    {
        [Header("引用")]
        [SerializeField]
        private LandingWarnFxView _view;

        [Header("演示")]
        [Tooltip("落点世界坐标（预览用固定点）")]
        [SerializeField]
        private Vector3 _landingPoint = Vector3.zero;

        [Tooltip("自动触发间隔（秒）；<=0 表示不自动触发，仅空格手动")]
        [SerializeField]
        private float _autoInterval = 3f;

        private float _timer;

        private void Update()
        {
            if (_view == null)
            {
                return;
            }

            if (_autoInterval > 0f)
            {
                _timer += Time.deltaTime;
                if (_timer >= _autoInterval)
                {
                    _timer = 0f;
                    _view.ShowAt(_landingPoint);
                }
            }

            if (Input.GetKeyDown(KeyCode.Space))
            {
                _timer = 0f;
                _view.ShowAt(_landingPoint);
            }
        }
    }
}