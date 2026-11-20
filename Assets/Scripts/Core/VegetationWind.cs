using System;
using UnityEngine;

namespace CasualPrototype.Core
{
    public sealed class VegetationWind : MonoBehaviour
    {
        [Serializable]
        private struct Plant
        {
            [SerializeField] internal MeshRenderer _renderer;
            [SerializeField] internal Vector4 _profile;
        }

        [SerializeField] private Plant[] _plants;
        private static readonly int s_windProfile = Shader.PropertyToID("_WindProfile");

        private void Awake()
        {
            if (_plants == null || _plants.Length == 0) return;
            var block = new MaterialPropertyBlock();
            foreach (Plant plant in _plants)
            {
                if (plant._renderer == null) continue;
                plant._renderer.GetPropertyBlock(block);
                block.SetVector(s_windProfile, plant._profile);
                plant._renderer.SetPropertyBlock(block);
            }
        }
    }
}
