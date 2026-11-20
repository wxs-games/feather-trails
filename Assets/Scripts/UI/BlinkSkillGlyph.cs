using UnityEngine;
using UnityEngine.UI;

namespace CasualPrototype.UI
{
    /// <summary>Original directional skill glyph drawn in the joystick handle.</summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class BlinkSkillGlyph : Graphic
    {
        private static readonly Color Feather = new Color(1f, .99f, .92f);
        private static readonly Color Orange = new Color(1f, .58f, .07f);
        private static readonly Color Overalls = new Color(.58f, .84f, .13f);
        private static readonly Color Outline = new Color(.13f, .27f, .32f);
        private static readonly Color Rim = new Color(.95f, .76f, .31f);
        private static readonly Color Enamel = new Color(.13f, .44f, .45f);
        private static readonly Color EnamelLight = new Color(.24f, .59f, .56f);
        [SerializeField] private bool _footprint;
        [SerializeField] private Texture2D _iconAtlas;

        public override Texture mainTexture => _iconAtlas != null ? _iconAtlas : base.mainTexture;

        internal void Configure(Texture2D atlas, bool footprint)
        {
            _iconAtlas = atlas;
            _footprint = footprint;
            raycastTarget = false;
            SetAllDirty();
        }

        protected override void OnPopulateMesh(VertexHelper vertices)
        {
            vertices.Clear();
            Rect rect = GetPixelAdjustedRect();
            float size = Mathf.Min(rect.width, rect.height);
            Vector2 origin = rect.center;
            if (_iconAtlas != null)
            {
                float u = _footprint ? 0f : .5f;
                float half = size * .5f;
                var tint = new Color(1f, 1f, 1f, color.a);
                vertices.AddVert(origin + new Vector2(-half, -half), tint, new Vector2(u, 0f));
                vertices.AddVert(origin + new Vector2(-half, half), tint, new Vector2(u, 1f));
                vertices.AddVert(origin + new Vector2(half, half), tint, new Vector2(u + .5f, 1f));
                vertices.AddVert(origin + new Vector2(half, -half), tint, new Vector2(u + .5f, 0f));
                vertices.AddTriangle(0, 1, 2);
                vertices.AddTriangle(2, 3, 0);
                return;
            }
            Oval(vertices, origin, size, 0f, 0f, .49f, .49f, Outline);
            Oval(vertices, origin, size, 0f, .015f, .457f, .457f, Rim);
            Oval(vertices, origin, size, 0f, .018f, .399f, .399f, Enamel);
            Oval(vertices, origin, size, -.035f, .09f, .33f, .30f, EnamelLight);
            size *= .71f;
            if (_footprint)
            {
                Oval(vertices, origin, size, 0f, -.08f, .285f, .335f, Outline);
                Oval(vertices, origin, size, -.20f, .14f, .165f, .235f, Outline);
                Oval(vertices, origin, size, 0f, .20f, .165f, .27f, Outline);
                Oval(vertices, origin, size, .20f, .14f, .165f, .235f, Outline);
                Oval(vertices, origin, size, 0f, -.08f, .25f, .30f, Orange);
                Oval(vertices, origin, size, -.20f, .14f, .13f, .20f, Orange);
                Oval(vertices, origin, size, 0f, .20f, .13f, .235f, Orange);
                Oval(vertices, origin, size, .20f, .14f, .13f, .20f, Orange);
                Oval(vertices, origin, size, -.08f, -.12f, .07f, .13f, new Color(1f, .74f, .23f));
                return;
            }
            Oval(vertices, origin, size, -.32f, .12f, .18f, .032f, Feather);
            Oval(vertices, origin, size, -.39f, -.04f, .13f, .033f, Feather);
            Oval(vertices, origin, size, -.23f, -.31f, .15f, .063f, Orange);
            Oval(vertices, origin, size, .17f, -.26f, .13f, .069f, Orange);
            Oval(vertices, origin, size, -.06f, -.12f, .26f, .20f, Outline);
            Oval(vertices, origin, size, -.06f, -.12f, .23f, .17f, Overalls);
            Oval(vertices, origin, size, -.18f, -.075f, .15f, .075f, Feather);
            Oval(vertices, origin, size, .08f, .018f, .05f, .05f, Orange);
            Oval(vertices, origin, size, .17f, .19f, .23f, .23f, Outline);
            Oval(vertices, origin, size, .17f, .19f, .20f, .20f, Feather);
            Oval(vertices, origin, size, .08f, .36f, .054f, .075f, Feather);
            Oval(vertices, origin, size, .37f, .13f, .16f, .073f, Orange);
            Oval(vertices, origin, size, .25f, .24f, .041f, .052f, Outline);
        }

        private void Oval(VertexHelper vertices, Vector2 origin, float size, float x, float y,
            float rx, float ry, Color tint)
        {
            const int segments = 24;
            tint.a *= color.a;
            Vector2 center = origin + new Vector2(x, y) * size;
            int start = vertices.currentVertCount;
            vertices.AddVert(center, tint, Vector2.zero);
            for (int i = 0; i < segments; i++)
            {
                float angle = i * (Mathf.PI * 2f / segments);
                var offset = new Vector2(Mathf.Cos(angle) * rx, Mathf.Sin(angle) * ry);
                vertices.AddVert(center + offset * size, tint, Vector2.zero);
                vertices.AddTriangle(start, start + 1 + i, start + 1 + (i + 1) % segments);
            }
        }
    }
}
