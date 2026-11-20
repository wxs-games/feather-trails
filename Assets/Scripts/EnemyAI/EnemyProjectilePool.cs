using UnityEngine;
using UnityEngine.Pool;

namespace CasualPrototype.EnemyAI
{
    /// <summary>
    /// 弹幕对象池（小怪 C，R-AI-003）：复用 <see cref="EnemyProjectile"/> 实例，
    /// 避免同屏弹幕频繁 Instantiate / Destroy 产生 GC（AGENTS.md 热路径零分配约定）。
    /// 由 EnemyAIController 用弹幕预制体创建；敌人销毁时随宿主一并销毁池内对象。
    /// </summary>
    public sealed class EnemyProjectilePool
    {
        private readonly ObjectPool<EnemyProjectile> _pool;

        /// <summary>以弹幕预制体创建一个对象池；parent 用于收纳池内对象。</summary>
        public EnemyProjectilePool(EnemyProjectile prefab, Transform parent, int defaultCapacity = 8, int maxSize = 32)
        {
            _pool = new ObjectPool<EnemyProjectile>(
                createFunc: () =>
                {
                    EnemyProjectile instance = UnityEngine.Object.Instantiate(prefab, parent);
                    instance.SetReleaseCallback(Release);
                    instance.gameObject.SetActive(false);
                    return instance;
                },
                actionOnGet: projectile => projectile.gameObject.SetActive(true),
                actionOnRelease: projectile => projectile.gameObject.SetActive(false),
                actionOnDestroy: projectile =>
                {
                    if (projectile != null)
                    {
                        UnityEngine.Object.Destroy(projectile.gameObject);
                    }
                },
                collectionCheck: false,
                defaultCapacity: Mathf.Max(1, defaultCapacity),
                maxSize: Mathf.Max(1, maxSize));
        }

        /// <summary>取一枚弹幕、摆位并发射。</summary>
        public EnemyProjectile Spawn(Vector3 position, Quaternion rotation, Vector3 direction, int damage, float speed, GameObject owner)
        {
            EnemyProjectile projectile = _pool.Get();
            projectile.transform.SetPositionAndRotation(position, rotation);
            projectile.Launch(direction, damage, speed, owner);
            return projectile;
        }

        private void Release(EnemyProjectile projectile)
        {
            _pool.Release(projectile);
        }

        /// <summary>清空池（销毁所有缓存与在用对象）。</summary>
        public void Clear()
        {
            _pool.Clear();
        }
    }
}
