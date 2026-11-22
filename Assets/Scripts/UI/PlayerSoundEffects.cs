using CasualPrototype.Combat;
using CasualPrototype.Core;
using UnityEngine;

namespace CasualPrototype.UI
{
    [RequireComponent(typeof(PlayerHealth), typeof(MovementController), typeof(AudioSource))]
    public sealed class PlayerSoundEffects : MonoBehaviour
    {
        [SerializeField] private AudioClip _hurt;
        [SerializeField] private AudioClip _teleport;
        [SerializeField] private Texture2D _blinkAtlas;
        [SerializeField] private Texture2D _startleAtlas;
        [SerializeField] private Texture2D _coconutAtlas;
        [SerializeField] private Texture2D _slimeAtlas;
        [SerializeField, Min(.01f)] private float _coconutDuration = .65f;
        [SerializeField, Min(.01f)] private float _slimeDuration = .45f;
        [SerializeField, Min(.01f)] private float _startleDuration = .65f;
        [SerializeField, Min(.01f)] private float _blinkDuration = .4f;
        [SerializeField, Range(0f, 1f)] private float _volume = 0.6f;
        private PlayerHealth _health;
        private MovementController _movement;
        private AudioSource _source;
        private Sprite[] _blinkFrames;
        private SpriteRenderer _departure;
        private SpriteRenderer _arrival;
        private Camera _blinkCamera;
        private float _blinkElapsed;
        private Sprite[] _startleFrames;
        private SpriteRenderer _startle;
        private float _startleElapsed;
        private const int FramesPerBurst = 16;
        private Sprite[] _coconutFrames;
        private Sprite[] _slimeFrames;
        private SpriteRenderer[] _coconutPool;
        private float[] _coconutAge;
        private int _nextCoconut;
        private SpriteRenderer _slime;
        private float _slimeAge;

        private void Awake()
        {
            _health = GetComponent<PlayerHealth>();
            _movement = GetComponent<MovementController>();
            _source = GetComponent<AudioSource>();
            _source.playOnAwake = false;
            _source.spatialBlend = 0f;
            _blinkCamera = Camera.main;
            if (_coconutAtlas != null)
            {
                _coconutFrames = BuildFrames(_coconutAtlas, 2);
                _coconutPool = new SpriteRenderer[4];
                _coconutAge = new float[_coconutPool.Length];
                for (int i = 0; i < _coconutPool.Length; i++)
                    _coconutPool[i] = CreateEffectRenderer("Coconut Impact", 2.2f);
            }
            if (_slimeAtlas != null)
            {
                _slimeFrames = BuildFrames(_slimeAtlas, 2);
                _slime = CreateEffectRenderer("Slime Contact Splash", 1.35f);
            }
            if (_startleAtlas != null)
            {
                _startleFrames = BuildFrames(_startleAtlas, 2);
                _startle = CreateEffectRenderer("Duck Startle", 2.15f);
            }
            if (_blinkAtlas == null) return;
            _blinkFrames = BuildFrames(_blinkAtlas, 4);
            _departure = CreateEffectRenderer("Blink Departure", 1.45f);
            _arrival = CreateEffectRenderer("Blink Arrival", 1.9f);
        }

        private static Sprite[] BuildFrames(Texture2D atlas, int rows)
        {
            var frames = new Sprite[8 * rows];
            int width = atlas.width / 8;
            int height = atlas.height / rows;
            for (int i = 0; i < frames.Length; i++)
            {
                var tile = new Rect(i % 8 * width + 1, (rows - 1 - i / 8) * height + 1, width - 2, height - 2);
                frames[i] = Sprite.Create(atlas, tile, new Vector2(.5f, .5f), width, 0, SpriteMeshType.FullRect);
            }
            return frames;
        }
        private void OnEnable()
        {
            _health.OnDamaged += PlayHurt;
            _movement.OnTeleported += PlayTeleport;
            _movement.OnLaunched += PlayStartle;
            CombatEvents.CoconutLanded += PlayCoconutImpact;
        }

        private void OnDisable()
        {
            _health.OnDamaged -= PlayHurt;
            _movement.OnTeleported -= PlayTeleport;
            _movement.OnLaunched -= PlayStartle;
            CombatEvents.CoconutLanded -= PlayCoconutImpact;
            if (_slime != null) _slime.enabled = false;
            if (_coconutPool != null)
                foreach (SpriteRenderer renderer in _coconutPool)
                    if (renderer != null) renderer.enabled = false;
            if (_startle != null) _startle.enabled = false;
            if (_departure != null) _departure.enabled = false;
            if (_arrival != null) _arrival.enabled = false;
        }

        private SpriteRenderer CreateEffectRenderer(string name, float size)
        {
            var effect = new GameObject(name);
            UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(effect, gameObject.scene);
            effect.transform.localScale = Vector3.one * size;
            var renderer = effect.AddComponent<SpriteRenderer>();
            renderer.enabled = false;
            return renderer;
        }

        private void Update()
        {
            if (_slime != null) TickImpact(_slime, _slimeFrames, _slimeDuration, ref _slimeAge);
            if (_coconutPool != null)
                for (int i = 0; i < _coconutPool.Length; i++)
                    TickImpact(_coconutPool[i], _coconutFrames, _coconutDuration, ref _coconutAge[i]);
            if (_startle != null && _startle.enabled)
            {
                _startleElapsed += Time.deltaTime;
                if (_startleElapsed >= _startleDuration) _startle.enabled = false;
                else _startle.sprite = _startleFrames[(int)(_startleElapsed / _startleDuration * FramesPerBurst)];
            }
            if (_departure == null || !_departure.enabled) return;
            _blinkElapsed += Time.deltaTime;
            if (_blinkElapsed >= _blinkDuration)
            {
                _departure.enabled = _arrival.enabled = false;
                return;
            }
            int frame = Mathf.Min(FramesPerBurst - 1, (int)(_blinkElapsed / _blinkDuration * FramesPerBurst));
            _departure.sprite = _blinkFrames[frame];
            _arrival.sprite = _blinkFrames[FramesPerBurst + frame];
        }

        private void OnDestroy()
        {
            if (_slime != null) Destroy(_slime.gameObject);
            if (_coconutPool != null)
                foreach (SpriteRenderer renderer in _coconutPool)
                    if (renderer != null) Destroy(renderer.gameObject);
            if (_slimeFrames != null)
                foreach (Sprite frame in _slimeFrames) Destroy(frame);
            if (_coconutFrames != null)
                foreach (Sprite frame in _coconutFrames) Destroy(frame);
            if (_startle != null) Destroy(_startle.gameObject);
            if (_startleFrames != null)
                foreach (Sprite frame in _startleFrames) Destroy(frame);
            if (_departure != null) Destroy(_departure.gameObject);
            if (_arrival != null) Destroy(_arrival.gameObject);
            if (_blinkFrames == null) return;
            foreach (Sprite frame in _blinkFrames) Destroy(frame);
        }

        private void PlayHurt(int damage, GameObject instigator) { if (_hurt != null) _source.PlayOneShot(_hurt, _volume); }
        private void PlayStartle()
        {
            if (_slime != null) ShowImpact(_slime, _slimeFrames, transform.position, ref _slimeAge);
            if (_startle == null) return;
            _startleElapsed = 0f;
            Quaternion facing = _blinkCamera != null ? _blinkCamera.transform.rotation : Quaternion.Euler(55f, 0f, 0f);
            _startle.transform.SetPositionAndRotation(transform.position + Vector3.up * .65f, facing);
            _startle.sprite = _startleFrames[0];
            _startle.enabled = true;
        }

        private void PlayCoconutImpact(Vector3 position)
        {
            if (_coconutPool == null) return;
            int index = _nextCoconut;
            _nextCoconut = (index + 1) % _coconutPool.Length;
            ShowImpact(_coconutPool[index], _coconutFrames, position, ref _coconutAge[index]);
        }

        private void ShowImpact(SpriteRenderer renderer, Sprite[] frames, Vector3 position, ref float age)
        {
            age = 0f;
            Quaternion facing = _blinkCamera != null ? _blinkCamera.transform.rotation : Quaternion.Euler(55f, 0f, 0f);
            renderer.transform.SetPositionAndRotation(position + Vector3.up * .35f, facing);
            renderer.sprite = frames[0];
            renderer.enabled = true;
        }

        private static void TickImpact(SpriteRenderer renderer, Sprite[] frames, float duration, ref float age)
        {
            if (renderer == null || !renderer.enabled) return;
            age += Time.deltaTime;
            if (age >= duration) renderer.enabled = false;
            else renderer.sprite = frames[Mathf.Min(frames.Length - 1, (int)(age / duration * frames.Length))];
        }
        private void PlayTeleport()
        {
            if (_teleport != null) _source.PlayOneShot(_teleport, _volume);
            if (_departure != null)
            {
                _blinkElapsed = 0f;
                Quaternion facing = _blinkCamera != null ? _blinkCamera.transform.rotation : Quaternion.Euler(55f, 0f, 0f);
                Vector3 lift = Vector3.up * .32f;
                _departure.transform.SetPositionAndRotation(_movement.TeleportOrigin + lift, facing);
                _arrival.transform.SetPositionAndRotation(transform.position + lift, facing);
                _departure.sprite = _blinkFrames[0];
                _arrival.sprite = _blinkFrames[FramesPerBurst];
                _departure.enabled = _arrival.enabled = true;
                return;
            }
            var color = new Color(0.49f, 0.95f, 1f, 0.85f);
            ShockwaveRing.Spawn(_movement.TeleportOrigin, 0.72f, color, 0.22f, 0.13f);
            ShockwaveRing.Spawn(transform.position, 1.05f, color, 0.29f, 0.13f);
        }
    }
}
