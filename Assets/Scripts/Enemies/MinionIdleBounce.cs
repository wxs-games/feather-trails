using UnityEngine;

namespace CasualPrototype.Enemies
{
    /// <summary>
    /// 无骨骼小怪的待机表现：上下浮动 + 轻微挤压拉伸。
    /// 挂在 prefab 根节点上，Update 内零分配；用 Time.deltaTime 累加，保证帧率无关。
    /// </summary>
    public class MinionIdleBounce : MonoBehaviour
    {
        [Header("浮动")]
        [Tooltip("上下浮动幅度（米）")]
        [SerializeField] private float _bobHeight = 0.05f;

        [Tooltip("上下浮动速度")]
        [SerializeField] private float _bobSpeed = 2.5f;

        [Header("挤压")]
        [Tooltip("挤压拉伸幅度（0.06 表示 ±6%）")]
        [SerializeField] private float _squashAmount = 0.06f;

        [Tooltip("挤压拉伸速度")]
        [SerializeField] private float _squashSpeed = 5f;

        private Vector3 _baseLocalPosition;
        private Vector3 _baseLocalScale;
        private float _time;

        private void Awake()
        {
            _baseLocalPosition = transform.localPosition;
            _baseLocalScale = transform.localScale;
        }

        private void Update()
        {
            _time += Time.deltaTime;

            var bob = Mathf.Sin(_time * _bobSpeed) * _bobHeight;
            transform.localPosition = _baseLocalPosition + Vector3.up * bob;

            var squash = 1f + Mathf.Sin(_time * _squashSpeed) * _squashAmount;
            transform.localScale = new Vector3(
                _baseLocalScale.x / squash,
                _baseLocalScale.y * squash,
                _baseLocalScale.z / squash);
        }
    }
}
