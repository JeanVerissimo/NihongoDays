using UnityEngine.UIElements;

namespace NihongoDays.Game
{
    /// <summary>Short forms for building panels.</summary>
    static class Ui
    {
        public static T Add<T>(this VisualElement parent, T item, string style) where T : VisualElement
        {
            item.AddToClassList(style);
            parent.Add(item);
            return item;
        }

        public static void Show(this VisualElement item, bool visible) => item.style.display = visible ? DisplayStyle.Flex : DisplayStyle.None;
    }
}
