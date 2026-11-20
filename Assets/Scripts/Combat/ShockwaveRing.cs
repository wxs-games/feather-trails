using UnityEngine;

namespace CasualPrototype.Combat
{
    /// <summary>
    /// 程序生成的扩散冲击波圆环（无需美术资源）。
    /// 使用 LineRenderer 绘制闭合圆，半径由小到大扩散、透明度线性衰减，到时自销毁。
    /// 共享一份运行时材质，避免每次生成都创建材质。
    /// </summary>
    [RequireComponent(typeof(LineRenderer))]
    public sealed class ShockwaveRing : MonoBehaviour
    {
        private const int Segments = 48;

        private static Material s_sharedMaterial;

        private LineRenderer _line;
        private float _maxRadius;
        private float _duration;
        private float _elapsed;
        private Color _color;
        private Vector3 _center;

        /// <summary>在指定位置生成一圈冲击波。</summary>
        public static ShockwaveRing Spawn(Vector3 position, float radius, Color color, float duration, float height)
        {
            var go = new GameObject("ShockwaveRing");
            var ring = go.AddComponent<ShockwaveRing>();
            ring.Init(position + Vector3.up * height, radius, color, duration);
            return ring;
        }

        private void Init(Vector3 center, float radius, Color color, float duration)
        {
            _center = center;
            _maxRadius = Mathf.Max(0.1f, radius);
            _duration = Mathf.Max(0.05f, duration);
            _color = color;

            _line = GetComponent<LineRenderer>();
            _line.useWorldSpace = true;
            _line.loop = true;
            _line.positionCount = Segments;
            _line.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            _line.receiveShadows = false;

            if (s_sharedMaterial == null)
            {
                var shader = Shader.Find("Sprites/Default");
                if (shader != null)
                {
                    s_sharedMaterial = new Material(shader);
                }
            }

            if (s_sharedMaterial != null)
            {
                _line.sharedMaterial = s_sharedMaterial;
            }

            transform.position = center;
            Apply(0f);
        }

        private void Update()
        {
            _elapsed += Time.deltaTime;
            float t = Mathf.Clamp01(_elapsed / _duration);
            Apply(t);

            if (t >= 1f)
            {
                Destroy(gameObject);
            }
        }

        private void Apply(float t)
        {
            float eased = 1f - (1f - t) * (1f - t);
            float radius = Mathf.Lerp(0.15f, _maxRadius, eased);
            float alpha = 1f - t;

            var c = _color;
            c.a *= alpha;
            _line.startColor = c;
            _line.endColor = c;
            _line.widthMultiplier = Mathf.Lerp(0.09f, 0.03f, t);

            for (int i = 0; i < Segments; i++)
            {
                float angle = (float)i / Segments * Mathf.PI * 2f;
                var p = new Vector3(
                    _center.x + Mathf.Cos(angle) * radius,
                    _center.y,
                    _center.z + Mathf.Sin(angle) * radius);
                _line.SetPosition(i, p);
            }
        }
    }
}
