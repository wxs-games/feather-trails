// ============================================================================
// 【模板】可入库资产基类：给需要被「按字符串 ID 反查」的 ScriptableObject 继承。
// 复制到 <工程根>/Assets/Scripts/Core/ 后由 Unity 编译。
// ============================================================================
using UnityEngine;

namespace GameFramework
{
    /// <summary>
    /// 带稳定 ID 的资产基类。
    ///
    /// 为什么需要：JsonUtility 不能序列化 ScriptableObject 引用。
    /// 存档里只能写字符串 ID，读档时必须靠一张「ID → 资产」的表反查回对象。
    /// 让所有可存档资产实现同一个 Id 约定，数据库就能用一份通用代码处理它们。
    /// </summary>
    public abstract class IdAsset : ScriptableObject
    {
        /// <summary>稳定且全局唯一的标识。一旦进过存档就不能改。</summary>
        public abstract string Id { get; }
    }
}
