using UnityEngine;

namespace CasualPrototype.WaveSystem
{
    /// <summary>A locked attack footprint in the same normalized XZ coordinates as the ground shader.</summary>
    internal readonly struct RuinsBossStrike
    {
        public readonly Vector3 Center;
        public readonly float Radius;
        // XY: stripe normal. Z: stripe offset or ring inner radius. W: stripe half width.
        public readonly Vector4 Mask;

        private RuinsBossStrike(Vector3 center, float radius, Vector4 mask)
        {
            Center = center;
            Radius = radius;
            Mask = mask;
        }

        public static RuinsBossStrike Circle(Vector3 center, float radius) => new RuinsBossStrike(center, radius, Vector4.zero);

        public static RuinsBossStrike OuterRing(Vector3 center, float radius, float safeRadius) =>
            new RuinsBossStrike(center, radius, new Vector4(0f, 0f, Mathf.Clamp01(safeRadius / radius), 0f));

        public static RuinsBossStrike Lane(Vector3 center, float radius, Vector3 aim, Vector3 forward, float halfWidth)
        {
            var normal = new Vector2(-forward.z, forward.x).normalized;
            Vector3 delta = aim - center;
            float offset = (normal.x * delta.x + normal.y * delta.z) / radius;
            return new RuinsBossStrike(center, radius, new Vector4(normal.x, normal.y, offset, halfWidth / radius));
        }

        public bool Contains(Vector3 position)
        {
            Vector3 delta = position - Center;
            var point = new Vector2(delta.x, delta.z) / Radius;
            float radiusSquared = point.sqrMagnitude;
            if (radiusSquared > 1f) return false;
            if (Mask.w > 0f) return Mathf.Abs(point.x * Mask.x + point.y * Mask.y - Mask.z) <= Mask.w;
            return radiusSquared >= Mask.z * Mask.z;
        }
    }
}
