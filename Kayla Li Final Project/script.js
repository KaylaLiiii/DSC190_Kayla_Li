(function () {
  const treeRoot = document.getElementById("treeRoot");
  const selectedId = document.getElementById("selectedId");
  const nodeTitle = document.getElementById("nodeTitle");
  const nodeStatus = document.getElementById("nodeStatus");
  const mathGoal = document.getElementById("mathGoal");
  const leanStateBefore = document.getElementById("leanStateBefore");
  const tactic = document.getElementById("tactic");
  const leanStateAfter = document.getElementById("leanStateAfter");
  const explanation = document.getElementById("explanation");
  const wrongMove = document.getElementById("wrongMove");
  const whyWrong = document.getElementById("whyWrong");
  const workspace = document.querySelector(".workspace");
  const columnResizer = document.getElementById("columnResizer");
  const treePanel = document.querySelector(".tree-panel");
  const treeScaleContainer = document.getElementById("treeScaleContainer");
  const treeCanvas = document.getElementById("treeCanvas");

  let selectedCard = null;

  function text(value) {
    return value && String(value).trim().length > 0 ? String(value) : "Not provided";
  }

  function statusClass(status) {
    if (status === "correct" || status === "wrong") {
      return status;
    }
    return "explanatory";
  }

  function visibleChildren(node) {
    return Array.isArray(node.children) ? node.children : [];
  }

  function renderTreeNode(node, isRoot) {
    const list = document.createElement("ul");
    list.className = isRoot ? "proof-tree root-tree" : "proof-tree";

    const item = document.createElement("li");
    const nodeStatusClass = statusClass(node.status);
    item.className = `proof-tree-item ${nodeStatusClass}-item`;

    const button = document.createElement("button");
    button.type = "button";
    button.className = `tree-node-card ${nodeStatusClass}`;
    button.dataset.nodeId = node.id;
    button.setAttribute("aria-label", `Show details for node ${node.id}`);

    const id = document.createElement("span");
    id.className = "tree-id";
    id.textContent = node.id;

    const title = document.createElement("span");
    title.className = "tree-title";
    title.textContent = node.title;

    const status = document.createElement("span");
    status.className = "tree-status";
    status.textContent = nodeStatusClass;

    button.append(id, title, status);
    button.addEventListener("click", () => selectNode(node, button));
    item.appendChild(button);

    const children = visibleChildren(node);
    if (children.length > 0) {
      const childList = document.createElement("ul");
      childList.className = "proof-tree children";
      children.forEach((child) => {
        childList.appendChild(renderTreeNode(child, false).firstElementChild);
      });
      item.appendChild(childList);
    }

    list.appendChild(item);
    return list;
  }

  function selectNode(node, card) {
    if (selectedCard) {
      selectedCard.classList.remove("active");
      selectedCard.removeAttribute("aria-current");
    }

    selectedCard = card;
    selectedCard.classList.add("active");
    selectedCard.setAttribute("aria-current", "true");

    const nodeStatusClass = statusClass(node.status);
    selectedId.textContent = `Node ${text(node.id)}`;
    nodeTitle.textContent = text(node.title);
    nodeStatus.textContent = nodeStatusClass;
    nodeStatus.className = `status-pill ${nodeStatusClass}`;

    mathGoal.textContent = text(node.mathGoal);
    leanStateBefore.textContent = text(node.leanStateBefore);
    tactic.textContent = text(node.tactic);
    leanStateAfter.textContent = text(node.leanStateAfter);
    explanation.textContent = text(node.explanation);
    wrongMove.textContent = text(node.wrongMove);
    whyWrong.textContent = text(node.whyWrong);
  }

  function clamp(value, min, max) {
    return Math.min(Math.max(value, min), max);
  }

  function setTreeColumn(width) {
    if (!workspace) {
      return;
    }

    const rect = workspace.getBoundingClientRect();
    const minTree = 320;
    const minDetail = 360;
    const resizerWidth = columnResizer ? columnResizer.offsetWidth : 12;
    const maxTree = Math.max(minTree, rect.width - minDetail - resizerWidth);
    const nextWidth = clamp(width, minTree, maxTree);
    workspace.style.setProperty("--tree-column", `${nextWidth}px`);
    requestAnimationFrame(fitTreeToPanel);
  }

  function fitTreeToPanel() {
    if (!treePanel || !treeScaleContainer || !treeCanvas) {
      return;
    }

    treeCanvas.style.setProperty("--tree-scale", "1");

    const panelWidth = treePanel.clientWidth;
    const naturalWidth = treeCanvas.scrollWidth;
    const naturalHeight = treeCanvas.scrollHeight;

    if (!panelWidth || !naturalWidth || !naturalHeight) {
      return;
    }

    const horizontalPadding = 36;
    const availableWidth = Math.max(1, panelWidth - horizontalPadding);
    const scale = Math.min(1.05, Math.max(0.55, availableWidth / naturalWidth));

    treeCanvas.style.setProperty("--tree-scale", String(scale));
    treeScaleContainer.style.height = `${Math.ceil(naturalHeight * scale) + 50}px`;
  }

  function initColumnResizer() {
    if (!workspace || !columnResizer) {
      return;
    }

    function resizeFromClientX(clientX) {
      const rect = workspace.getBoundingClientRect();
      setTreeColumn(clientX - rect.left);
    }

    columnResizer.addEventListener("pointerdown", (event) => {
      event.preventDefault();
      document.body.classList.add("resizing-columns");
      columnResizer.setPointerCapture(event.pointerId);
      resizeFromClientX(event.clientX);
    });

    columnResizer.addEventListener("pointermove", (event) => {
      if (!document.body.classList.contains("resizing-columns")) {
        return;
      }
      resizeFromClientX(event.clientX);
    });

    function stopResize(event) {
      document.body.classList.remove("resizing-columns");
      if (columnResizer.hasPointerCapture(event.pointerId)) {
        columnResizer.releasePointerCapture(event.pointerId);
      }
    }

    columnResizer.addEventListener("pointerup", stopResize);
    columnResizer.addEventListener("pointercancel", stopResize);

    columnResizer.addEventListener("keydown", (event) => {
      if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") {
        return;
      }

      event.preventDefault();
      const treeWidth = workspace.getBoundingClientRect().width;
      const current =
        workspace.querySelector(".tree-panel").getBoundingClientRect().width;
      const delta = event.key === "ArrowLeft" ? -32 : 32;
      setTreeColumn(clamp(current + delta, 320, treeWidth));
    });
  }

  function init() {
    if (typeof proofTree === "undefined") {
      treeRoot.textContent = "Proof tree data was not loaded.";
      return;
    }

    treeRoot.appendChild(renderTreeNode(proofTree, true));
    const firstCard = treeRoot.querySelector(".tree-node-card");
    selectNode(proofTree, firstCard);
    requestAnimationFrame(() => {
      fitTreeToPanel();
    });
    initColumnResizer();

    if ("ResizeObserver" in window && treePanel) {
      const treeResizeObserver = new ResizeObserver(() => fitTreeToPanel());
      treeResizeObserver.observe(treePanel);
    }

    window.addEventListener("resize", fitTreeToPanel);
  }

  init();
})();
