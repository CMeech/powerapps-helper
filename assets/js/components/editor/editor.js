import { EditorView, basicSetup } from "codemirror";

/**
 * Initialize a CodeMirror editor on a given element.
 * Usage: call window.createEditor(element, options) from Alpine or inline script.
 */
window.createEditor = function(element, options = {}) {
    const {
        content = "",
        readOnly = false,
        onUpdate = null,
    } = options;

    const extensions = [basicSetup];

    if (readOnly) {
        extensions.push(EditorView.editable.of(false));
    }

    if (onUpdate) {
        extensions.push(EditorView.updateListener.of((update) => {
            if (update.docChanged) {
                onUpdate(update.state.doc.toString());
            }
        }));
    }

    const view = new EditorView({
        doc: content,
        extensions: extensions,
        parent: element,
    });
    return view;
};
