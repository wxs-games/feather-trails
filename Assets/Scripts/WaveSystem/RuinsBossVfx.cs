using System.Collections.Generic;
using CasualPrototype.Core;
using UnityEngine;
using UnityEngine.Rendering;

namespace CasualPrototype.WaveSystem
{
    public sealed class RuinsBossVfx : MonoBehaviour
    {
        [Header("地面效果")]
        [SerializeField] private Material _groundMaterial;
        [SerializeField, Min(0f)] private float _groundLift = 0.19f;
        [SerializeField, Min(0.1f)] private float _arrivalRadius = 3.45f;
        [SerializeField, Min(0.1f)] private float _arrivalDuration = 0.9f;
        [SerializeField, Min(0.1f)] private float _chargeRadius = 2.65f;
        [SerializeField, Min(0.1f)] private float _impactDuration = 1f;
        [SerializeField, Min(0.1f)] private float _domainIgnitionDuration = 0.52f;

        [Header("粒子")]
        [SerializeField] private ParticleSystem _arrivalMotes;
        [SerializeField] private ParticleSystem _chargeMotes;
        [SerializeField] private ParticleSystem _impactDust;

        [Header("音效")]
        [SerializeField] private AudioSource _audioSource;
        [SerializeField] private AudioClip _arrivalSound;
        [SerializeField, Range(0f, 1f)] private float _arrivalVolume = 0.68f;
        [SerializeField] private AudioClip _slamSound;
        [SerializeField, Range(0f, 1f)] private float _slamVolume = 0.82f;

        private GroundEffect _arrival;
        private GroundEffect _charge;
        private GroundEffect _warning;
        private GroundEffect _impact;
        private GroundEffect _domain;

        public bool UsesGroundEffects => _warning != null;

        private void Awake()
        {
            if (_groundMaterial == null) return;
            _arrival = new GroundEffect(transform, _groundMaterial, "Arrival Seal", 0);
            _charge = new GroundEffect(transform, _groundMaterial, "Charge Arc", 1);
            _warning = new GroundEffect(transform, _groundMaterial, "Slam Warning", 2);
            _impact = new GroundEffect(transform, _groundMaterial, "Slam Shockwave", 3);
            _domain = new GroundEffect(transform, _groundMaterial, "Duel Domain", 4, holdAfterCompletion: true);
        }

        public void ShowDomain(Vector3 center, float radius, Vector3 bossPosition, MovementController terrain)
        {
            if (_domain == null) return;
            Vector3 direction = bossPosition - center;
            float startTurn = Mathf.Atan2(direction.z, direction.x) / (Mathf.PI * 2f) + 0.5f;
            _domain.Show(center, radius, _domainIgnitionDuration, _groundLift, terrain, startTurn);
        }

        public void PlayArrival(Vector3 position, MovementController terrain)
        {
            _arrival.Show(position, _arrivalRadius, _arrivalDuration, _groundLift, terrain);
            PlayParticles(_arrivalMotes, position);
            PlaySound(_arrivalSound, _arrivalVolume);
        }

        internal void PlayWindup(Vector3 bossPosition, RuinsBossStrike strike, float duration, MovementController terrain)
        {
            _charge.Show(bossPosition, _chargeRadius, duration, _groundLift, terrain);
            _warning.Show(strike.Center, strike.Radius, duration, _groundLift, terrain, strikeMask: strike.Mask);
            PlayParticles(_chargeMotes, bossPosition);
        }

        internal void PlaySlam(RuinsBossStrike strike, Vector3 impactPosition, MovementController terrain)
        {
            _warning.Hide();
            _charge.Hide();
            StopParticles(_chargeMotes);
            _impact.Show(strike.Center, strike.Radius, _impactDuration, _groundLift, terrain, strikeMask: strike.Mask);
            PlayParticles(_impactDust, impactPosition);
            PlaySound(_slamSound, _slamVolume);
        }

        public void StopEffects()
        {
            _arrival?.Hide();
            _charge?.Hide();
            _warning?.Hide();
            _impact?.Hide();
            _domain?.Hide();
            StopParticles(_arrivalMotes);
            StopParticles(_chargeMotes);
            StopParticles(_impactDust);
            if (_audioSource != null) _audioSource.Stop();
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _arrival?.Advance(dt);
            _charge?.Advance(dt);
            _warning?.Advance(dt);
            _impact?.Advance(dt);
            _domain?.Advance(dt);
        }

        private void OnDestroy()
        {
            _arrival?.Release();
            _charge?.Release();
            _warning?.Release();
            _impact?.Release();
            _domain?.Release();
        }

        private void PlaySound(AudioClip clip, float volume)
        {
            if (_audioSource != null && clip != null)
                _audioSource.PlayOneShot(clip, volume);
        }

        private static void PlayParticles(ParticleSystem particles, Vector3 position)
        {
            if (particles == null) return;
            StopParticles(particles);
            particles.transform.position = position;
            particles.Play(true);
        }

        private static void StopParticles(ParticleSystem particles)
        {
            if (particles != null)
                particles.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        }

        private sealed class GroundEffect
        {
            private const int GridSize = 9;
            private const int VertexCount = GridSize * GridSize;
            private const int EdgeRefinementSteps = 6;
            private static readonly int s_stageId = Shader.PropertyToID("_Stage");
            private static readonly int s_progressId = Shader.PropertyToID("_Progress");
            private static readonly int s_startTurnId = Shader.PropertyToID("_DomainStartTurn");
            private static readonly int s_strikeMaskId = Shader.PropertyToID("_StrikeMask");

            private readonly Mesh _mesh;
            private readonly MeshRenderer _renderer;
            private readonly MaterialPropertyBlock _properties = new MaterialPropertyBlock();
            private readonly Vector2[] _uvs = new Vector2[VertexCount];
            private readonly bool[] _onGround = new bool[VertexCount];
            private readonly List<Vector3> _surface = new List<Vector3>(VertexCount + GridSize * 16);
            private readonly List<Vector2> _surfaceUvs = new List<Vector2>(VertexCount + GridSize * 16);
            private readonly List<int> _triangles = new List<int>((GridSize - 1) * (GridSize - 1) * 8);
            private readonly int[] _clippedTriangle = new int[4];
            private readonly bool _holdAfterCompletion;
            private float _duration;
            private float _elapsed;

            public GroundEffect(Transform parent, Material material, string name, int stage, bool holdAfterCompletion = false)
            {
                _holdAfterCompletion = holdAfterCompletion;
                var surface = new GameObject(name);
                surface.transform.SetParent(parent, false);
                _mesh = new Mesh { name = name };
                _mesh.MarkDynamic();
                for (int i = 0; i < VertexCount; i++)
                    _uvs[i] = new Vector2(i % GridSize, i / GridSize) / (GridSize - 1f);
                surface.AddComponent<MeshFilter>().sharedMesh = _mesh;
                _renderer = surface.AddComponent<MeshRenderer>();
                _renderer.sharedMaterial = material;
                _renderer.shadowCastingMode = ShadowCastingMode.Off;
                _renderer.receiveShadows = false;
                _renderer.enabled = false;
                _properties.SetFloat(s_stageId, stage);
            }

            public void Show(Vector3 center, float radius, float duration, float lift, MovementController terrain,
                float startTurn = 0f, Vector4 strikeMask = default)
            {
                _renderer.transform.position = center;
                _surface.Clear();
                _surfaceUvs.Clear();
                for (int i = 0; i < VertexCount; i++)
                {
                    Vector2 offset = (_uvs[i] * 2f - Vector2.one) * radius;
                    Vector3 sample = center + new Vector3(offset.x, 0f, offset.y);
                    Vector3 point = sample;
                    _onGround[i] = terrain == null || terrain.TryGetGroundPosition(sample, out point);
                    _surface.Add(point - center + Vector3.up * lift);
                    _surfaceUvs.Add(_uvs[i]);
                }

                _triangles.Clear();
                for (int row = 0; row < GridSize - 1; row++)
                {
                    for (int col = 0; col < GridSize - 1; col++)
                    {
                        int corner = row * GridSize + col;
                        AddGroundTriangle(corner, corner + GridSize, corner + 1, terrain, center, lift);
                        AddGroundTriangle(corner + 1, corner + GridSize, corner + GridSize + 1, terrain, center, lift);
                    }
                }
                _mesh.Clear();
                _mesh.SetVertices(_surface);
                _mesh.SetUVs(0, _surfaceUvs);
                _mesh.SetTriangles(_triangles, 0, false);
                _mesh.RecalculateBounds();
                _duration = duration;
                _elapsed = 0f;
                _properties.SetFloat(s_startTurnId, startTurn);
                _properties.SetVector(s_strikeMaskId, strikeMask);
                SetProgress(0f);
                _renderer.enabled = _triangles.Count > 0;
            }

            public void Advance(float dt)
            {
                if (!_renderer.enabled || dt <= 0f || _elapsed >= _duration) return;
                _elapsed = Mathf.Min(_elapsed + dt, _duration);
                if (!_holdAfterCompletion && _elapsed >= _duration)
                {
                    Hide();
                    return;
                }
                SetProgress(_elapsed / _duration);
            }

            public void Hide() => _renderer.enabled = false;

            public void Release() => Object.Destroy(_mesh);

            private void AddGroundTriangle(int a, int b, int c, MovementController terrain, Vector3 center, float lift)
            {
                if (_onGround[a] && _onGround[b] && _onGround[c])
                {
                    AddTriangle(a, b, c);
                    return;
                }
                if (!_onGround[a] && !_onGround[b] && !_onGround[c]) return;

                int count = 0;
                ClipEdge(a, b, terrain, center, lift, ref count);
                ClipEdge(b, c, terrain, center, lift, ref count);
                ClipEdge(c, a, terrain, center, lift, ref count);
                for (int i = 1; i < count - 1; i++)
                    AddTriangle(_clippedTriangle[0], _clippedTriangle[i], _clippedTriangle[i + 1]);
            }

            private void ClipEdge(int a, int b, MovementController terrain, Vector3 center, float lift, ref int count)
            {
                if (_onGround[a]) _clippedTriangle[count++] = a;
                if (_onGround[a] == _onGround[b]) return;

                int inside = _onGround[a] ? a : b;
                int outside = _onGround[a] ? b : a;
                float low = 0f;
                float high = 1f;
                Vector3 edge = _surface[inside];
                for (int i = 0; i < EdgeRefinementSteps; i++)
                {
                    float fraction = (low + high) * 0.5f;
                    Vector3 sample = center + Vector3.Lerp(_surface[inside], _surface[outside], fraction);
                    if (terrain.TryGetGroundPosition(sample, out Vector3 ground))
                    {
                        low = fraction;
                        edge = ground - center + Vector3.up * lift;
                    }
                    else
                    {
                        high = fraction;
                    }
                }

                _clippedTriangle[count++] = _surface.Count;
                _surface.Add(edge);
                _surfaceUvs.Add(Vector2.Lerp(_uvs[inside], _uvs[outside], low));
            }

            private void AddTriangle(int a, int b, int c)
            {
                _triangles.Add(a);
                _triangles.Add(b);
                _triangles.Add(c);
            }

            private void SetProgress(float progress)
            {
                _properties.SetFloat(s_progressId, progress);
                _renderer.SetPropertyBlock(_properties);
            }
        }
    }
}
