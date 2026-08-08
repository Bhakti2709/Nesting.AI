import React, { useEffect, useState, useRef } from "react";
import {
  machineService,
  materialService,
  partService,
  sheetService,
  nestingService,
  analyticsService,
  exportService,
} from "./api/client";

// Clean SVG Icons replacing all garbled Unicode font characters
const Icons = {
  Home: () => (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
      <polyline points="9 22 9 12 15 12 15 22"/>
    </svg>
  ),
  Plus: () => (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
      <line x1="12" y1="5" x2="12" y2="19"/>
      <line x1="5" y1="12" x2="19" y2="12"/>
    </svg>
  ),
  History: () => (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10"/>
      <polyline points="12 6 12 16 14"/>
    </svg>
  ),
  Analytics: () => (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <line x1="18" y1="20" x2="18" y2="10"/>
      <line x1="12" y1="20" x2="12" y2="4"/>
      <line x1="6" y1="20" x2="6" y2="14"/>
    </svg>
  ),
  Camera: () => (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/>
      <circle cx="12" cy="13" r="3"/>
    </svg>
  ),
  Gallery: () => (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
      <circle cx="8.5" cy="8.5" r="1.5"/>
      <polyline points="21 15 16 10 5 21"/>
    </svg>
  ),
  Settings: () => (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="3"/>
      <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>
    </svg>
  ),
  ArrowLeft: () => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <line x1="19" y1="12" x2="5" y2="12"/>
      <polyline points="12 19 5 12 12 5"/>
    </svg>
  ),
  ArrowRight: () => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <line x1="5" y1="12" x2="19" y2="12"/>
      <polyline points="12 5 19 12 12 19"/>
    </svg>
  ),
  Zap: () => (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" stroke="none">
      <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
    </svg>
  ),
  Check: () => (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="20 6 9 17 4 12"/>
    </svg>
  ),
  Upload: () => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
      <polyline points="17 8 12 3 7 8"/>
      <line x1="12" y1="3" x2="12" y2="15"/>
    </svg>
  ),
  Rotate: () => (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/>
    </svg>
  )
};

function App() {
  const [activeTab, setActiveTab] = useState("Dashboard"); // Dashboard, NewNest, History, Analytics
  const [nestStep, setNestStep] = useState(1); // 1: Machine/Mat, 2: Sheet, 3: Parts, 4: Optimize, 5: Results

  // Backend Data
  const [machines, setMachines] = useState([]);
  const [materials, setMaterials] = useState([]);
  const [parts, setParts] = useState([]);
  const [summary, setSummary] = useState(null);
  const [historyJobs, setHistoryJobs] = useState([]);

  // Selections
  const [selectedMachine, setSelectedMachine] = useState(null);
  const [selectedMaterial, setSelectedMaterial] = useState(null);
  const [sheetWidth, setSheetWidth] = useState(3000);
  const [sheetHeight, setSheetHeight] = useState(1500);
  const [createdSheet, setCreatedSheet] = useState(null);
  const [capturedImagePreview, setCapturedImagePreview] = useState(null);

  // Live Camera Video Modal
  const [showCameraModal, setShowCameraModal] = useState(false);
  const videoRef = useRef(null);

  // Parts Quantity Map
  const [quantities, setQuantities] = useState({});

  // Optimization Parameters
  const [objective, setObjective] = useState("MINIMIZE_WASTE");
  const [kerfMm, setKerfMm] = useState(0.2);
  const [allowRotation, setAllowRotation] = useState(true);

  // Results, Baseline & Layout State
  const [activeJob, setActiveJob] = useState(null);
  const [layoutViewMode, setLayoutViewMode] = useState("OPTIMIZED"); // OPTIMIZED, BASELINE
  const [layout, setLayout] = useState([]);
  const [selectedPartIdx, setSelectedPartIdx] = useState(null);
  const [validationMsg, setValidationMsg] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchInitialData();
  }, []);

  const fetchInitialData = async () => {
    try {
      const [mRes, matRes, pRes, sumRes, histRes] = await Promise.all([
        machineService.getMachines(),
        materialService.getMaterials(),
        partService.getParts(),
        analyticsService.getSummary(),
        nestingService.getJobs(),
      ]);

      setMachines(mRes.data || []);
      setMaterials(matRes.data || []);
      setParts(pRes.data || []);
      setSummary(sumRes.data || null);
      setHistoryJobs(histRes.data || []);

      if (mRes.data && mRes.data.length > 0) setSelectedMachine(mRes.data[0]);
      if (matRes.data && matRes.data.length > 0) setSelectedMaterial(matRes.data[0]);

      const initialQty = {};
      (pRes.data || []).forEach((p) => {
        initialQty[p.id] = 2;
      });
      setQuantities(initialQty);
    } catch (err) {
      console.log("Error contacting LaserNest AI backend:", err);
    }
  };

  // HTML5 Live Camera Video Handler
  const startLiveCamera = async () => {
    setShowCameraModal(true);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    } catch (err) {
      alert("Unable to access live camera stream. Using photo upload fallback.");
      setShowCameraModal(false);
    }
  };

  const captureCameraFrame = () => {
    if (!videoRef.current) return;
    const canvas = document.createElement("canvas");
    canvas.width = videoRef.current.videoWidth || 1280;
    canvas.height = videoRef.current.videoHeight || 720;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(videoRef.current, 0, 0, canvas.width, canvas.height);

    canvas.toBlob((blob) => {
      if (blob) {
        const file = new File([blob], "sheet_capture.jpg", { type: "image/jpeg" });
        handleUploadSheetPhoto(file);
      }
    }, "image/jpeg");

    stopLiveCamera();
  };

  const stopLiveCamera = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      videoRef.current.srcObject.getTracks().forEach((track) => track.stop());
    }
    setShowCameraModal(false);
  };

  const handleUploadSheetPhoto = async (file) => {
    if (!file) return;

    const previewUrl = URL.createObjectURL(file);
    setCapturedImagePreview(previewUrl);

    setLoading(true);
    try {
      const res = await sheetService.analyzeSheet(file, sheetWidth, sheetHeight);
      setLoading(false);

      if (res.data && res.data.visualization_url) {
        setCapturedImagePreview(`http://127.0.0.1:8000${res.data.visualization_url}`);
      }
      alert("Sheet edges & usable boundaries detected successfully!");
    } catch (err) {
      setLoading(false);
      alert("Note: Image captured. Local sheet boundary active.");
    }
  };

  const handleDXFUpload = async (file) => {
    if (!file) return;
    setLoading(true);
    try {
      const res = await partService.importDXF(file);
      setLoading(false);
      alert(`DXF Part "${res.data.name}" imported successfully!`);
      const updatedParts = await partService.getParts();
      setParts(updatedParts.data);
      setQuantities((prev) => ({ ...prev, [res.data.id]: 2 }));
    } catch (err) {
      setLoading(false);
      alert("DXF Import Error: " + (err.response?.data?.detail || err.message));
    }
  };

  const handleSheetConfirm = async () => {
    setLoading(true);
    try {
      const payload = {
        width_mm: Number(sheetWidth),
        height_mm: Number(sheetHeight),
        machine_id: selectedMachine?.id,
        material_id: selectedMaterial?.id,
        detected_geometry: {
          sheet_polygon: [
            [0, 0],
            [Number(sheetWidth), 0],
            [Number(sheetWidth), Number(sheetHeight)],
            [0, Number(sheetHeight)],
          ],
          holes: [],
        },
        usable_area_mm2: Number(sheetWidth) * Number(sheetHeight),
      };
      const res = await sheetService.createSheet(payload);
      setCreatedSheet(res.data);
      setLoading(false);
      setNestStep(3);
    } catch (err) {
      setLoading(false);
      alert("Sheet registration failed: " + err.message);
    }
  };

  const handleRunOptimization = async () => {
    setLoading(true);

    let mList = machines;
    let matList = materials;
    let pList = parts;

    // Fetch latest machines/materials if state was empty
    if (mList.length === 0 || matList.length === 0) {
      try {
        const [mRes, matRes, pRes] = await Promise.all([
          machineService.getMachines(),
          materialService.getMaterials(),
          partService.getParts()
        ]);
        mList = mRes.data || [];
        matList = matRes.data || [];
        pList = pRes.data || [];
        setMachines(mList);
        setMaterials(matList);
        setParts(pList);
      } catch (err) {
        console.log("Fetch fallback error:", err);
      }
    }

    let activeMachine = selectedMachine || (mList.length > 0 ? mList[0] : null);
    let activeMaterial = selectedMaterial || (matList.length > 0 ? matList[0] : null);
    let activeSheet = createdSheet;

    if (!activeMachine && mList.length > 0) {
      activeMachine = mList[0];
      setSelectedMachine(activeMachine);
    }
    if (!activeMaterial && matList.length > 0) {
      activeMaterial = matList[0];
      setSelectedMaterial(activeMaterial);
    }

    // Auto-register sheet if missing or refreshed
    if (!activeSheet && activeMachine && activeMaterial) {
      try {
        const sheetPayload = {
          width_mm: Number(sheetWidth || 3000),
          height_mm: Number(sheetHeight || 1500),
          machine_id: activeMachine.id,
          material_id: activeMaterial.id,
          detected_geometry: {
            sheet_polygon: [
              [0, 0],
              [Number(sheetWidth || 3000), 0],
              [Number(sheetWidth || 3000), Number(sheetHeight || 1500)],
              [0, Number(sheetHeight || 1500)],
            ],
            holes: [],
          },
          usable_area_mm2: Number(sheetWidth || 3000) * Number(sheetHeight || 1500),
        };
        const sheetRes = await sheetService.createSheet(sheetPayload);
        activeSheet = sheetRes.data;
        setCreatedSheet(activeSheet);
      } catch (err) {
        console.log("Auto sheet setup error:", err);
      }
    }

    if (!activeMachine || !activeMaterial || !activeSheet) {
      setLoading(false);
      alert("Unable to initialize machine or material. Please check backend connection.");
      return;
    }

    let partInputs = Object.entries(quantities)
      .filter(([_, qty]) => Number(qty) > 0)
      .map(([part_id, quantity]) => ({ part_id, quantity: Number(quantity) }));

    if (partInputs.length === 0 && pList.length > 0) {
      const defaultQtyMap = {};
      pList.slice(0, 3).forEach((p) => {
        defaultQtyMap[p.id] = 2;
        partInputs.push({ part_id: p.id, quantity: 2 });
      });
      setQuantities((prev) => ({ ...prev, ...defaultQtyMap }));
    }

    try {
      const payload = {
        machine_id: activeMachine.id,
        material_id: activeMaterial.id,
        sheet_id: activeSheet.id,
        parts: partInputs,
        objective: objective,
        kerf_mm: Number(kerfMm),
        spacing_mm: 1.0,
        time_limit_seconds: 15,
      };

      const res = await nestingService.createJob(payload);
      setLoading(false);

      if (res.data) {
        setActiveJob(res.data);
        if (res.data.result) {
          setLayout(res.data.result.layout_geometry || []);
        }
        setNestStep(5);
        fetchInitialData();
      }
    } catch (err) {
      setLoading(false);
      alert("Job execution error: " + err.message);
    }
  };

  // Manual Fine-Tuning Rotation Handler with Backend Validation
  const handleRotateSelectedPart = async () => {
    if (selectedPartIdx === null || !layout[selectedPartIdx]) return;
    const currPart = layout[selectedPartIdx];
    const newRot = (currPart.rotation + 90) % 360;

    try {
      const vRes = await nestingService.validateLayout({
        sheet_width: sheetWidth,
        sheet_height: sheetHeight,
        target_part: currPart,
        target_x: currPart.x,
        target_y: currPart.y,
        target_rotation: newRot,
        placed_layout: layout,
        target_index: selectedPartIdx,
        kerf_mm: kerfMm,
        spacing_mm: 1.0,
      });

      if (vRes.data && vRes.data.valid) {
        const updated = [...layout];
        updated[selectedPartIdx].rotation = newRot;
        setLayout(updated);
        setValidationMsg({ type: "success", text: "Rotation valid!" });
      } else {
        setValidationMsg({ type: "error", text: vRes.data.message || "Invalid rotation." });
      }
    } catch (err) {
      setValidationMsg({ type: "error", text: "Validation error." });
    }
  };

  const handleQtyChange = (partId, delta) => {
    const curr = quantities[partId] || 0;
    const next = Math.max(0, curr + delta);
    setQuantities({ ...quantities, [partId]: next });
  };

  const handleFillAll = (multiplier) => {
    const updated = {};
    parts.forEach((p) => {
      updated[p.id] = multiplier;
    });
    setQuantities(updated);
  };

  const handleDownloadDXF = () => {
    if (!activeJob?.id) return;
    window.open(exportService.getDXFUrl(activeJob.id), "_blank");
  };

  const handleDownloadPDF = () => {
    if (!activeJob?.id) return;
    window.open(exportService.getPDFUrl(activeJob.id), "_blank");
  };

  const svgW = 400;
  const svgH = (sheetHeight / sheetWidth) * svgW;
  const scaleX = svgW / sheetWidth;
  const scaleY = svgH / sheetHeight;

  const partColors = ["#FF5D1D", "#EAB308", "#38BDF8", "#22C55E", "#A855F7", "#F97316", "#14B8A6", "#EC4899"];

  return (
    <div
      style={{
        minHeight: "100vh",
        backgroundColor: "#0B0F19",
        color: "#F8FAFC",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
      }}
    >
      {/* Container Viewport */}
      <div
        style={{
          width: "100%",
          maxWidth: "480px",
          minHeight: "100vh",
          backgroundColor: "#0F1626",
          display: "flex",
          flexDirection: "column",
          position: "relative",
          boxShadow: "0 0 50px rgba(0,0,0,0.8)",
        }}
      >
        {/* APP HEADER */}
        <div
          style={{
            padding: "20px 20px 15px 20px",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            borderBottom: "1px solid #1E293B",
          }}
        >
          <div>
            <div style={{ fontSize: "22px", fontWeight: "800", color: "#FF5D1D", letterSpacing: "1px" }}>
              LASERNEST AI
            </div>
            <div style={{ fontSize: "12px", color: "#94A3B8", marginTop: "2px" }}>
              Intelligent Material Optimization
            </div>
          </div>
          <div
            style={{
              width: "38px",
              height: "38px",
              borderRadius: "10px",
              backgroundColor: "#1E293B",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "#94A3B8",
              cursor: "pointer",
            }}
          >
            <Icons.Settings />
          </div>
        </div>

        {/* MAIN CONTENT AREA */}
        <div style={{ flex: 1, padding: "20px", overflowY: "auto", paddingBottom: "100px" }}>
          
          {/* TAB 1: DASHBOARD */}
          {activeTab === "Dashboard" && (
            <div>
              <div
                onClick={() => {
                  setActiveTab("NewNest");
                  setNestStep(1);
                }}
                style={{
                  backgroundColor: "#FF5D1D",
                  borderRadius: "16px",
                  padding: "20px",
                  cursor: "pointer",
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  boxShadow: "0 10px 25px rgba(255, 93, 29, 0.3)",
                  marginBottom: "25px",
                }}
              >
                <div>
                  <div style={{ fontSize: "20px", fontWeight: "700", color: "#FFFFFF" }}>
                    Start New Nest
                  </div>
                  <div style={{ fontSize: "13px", color: "rgba(255,255,255,0.8)", marginTop: "4px" }}>
                    Scan sheet · Import DXF · Optimize
                  </div>
                </div>
                <div style={{ color: "#FFFFFF" }}>
                  <Icons.ArrowRight />
                </div>
              </div>

              <div style={{ fontSize: "16px", fontWeight: "700", color: "#FFFFFF", marginBottom: "12px" }}>
                Recent System Yield
              </div>
              <div
                style={{
                  backgroundColor: "#161F33",
                  borderRadius: "16px",
                  padding: "25px",
                  textAlign: "center",
                  border: "1px dashed #26334D",
                  marginBottom: "25px",
                }}
              >
                {summary && summary.total_jobs > 0 ? (
                  <div>
                    <div style={{ fontSize: "28px", fontWeight: "800", color: "#22C55E" }}>
                      {summary.avg_utilization}% Avg Yield
                    </div>
                    <div style={{ fontSize: "13px", color: "#94A3B8", marginTop: "4px" }}>
                      {summary.total_jobs} Jobs Completed · ₹{summary.total_cost_saved_inr} Saved
                    </div>
                  </div>
                ) : (
                  <div>
                    <div style={{ fontSize: "15px", fontWeight: "600", color: "#FFFFFF", marginBottom: "6px" }}>
                      System Ready
                    </div>
                    <div style={{ fontSize: "13px", color: "#64748B" }}>
                      Start your first nesting job to view metrics
                    </div>
                  </div>
                )}
              </div>

              <div style={{ fontSize: "16px", fontWeight: "700", color: "#FFFFFF", marginBottom: "12px" }}>
                End-to-End Workflow
              </div>
              <div style={{ backgroundColor: "#161F33", borderRadius: "16px", padding: "15px 20px" }}>
                {[
                  { num: 1, title: "Machine & Material", desc: "Choose laser cutter bed and material sheet" },
                  { num: 2, title: "CV Sheet Analysis", desc: "Photograph sheet to detect boundary & cutouts" },
                  { num: 3, title: "DXF CAD Import", desc: "Upload DXF or select parts from library" },
                  { num: 4, title: "Hybrid GA+SA Engine", desc: "Genetic optimization packs parts tight" },
                  { num: 5, title: "Export & Analytics", desc: "Download industrial DXF & PDF report" },
                ].map((item, idx) => (
                  <div
                    key={idx}
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: "15px",
                      padding: "12px 0",
                      borderBottom: idx < 4 ? "1px solid #202B42" : "none",
                    }}
                  >
                    <div
                      style={{
                        width: "28px",
                        height: "28px",
                        borderRadius: "8px",
                        backgroundColor: "#FF5D1D",
                        color: "#FFFFFF",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        fontWeight: "700",
                        fontSize: "13px",
                      }}
                    >
                      {item.num}
                    </div>
                    <div style={{ flex: 1 }}>
                      <div style={{ fontSize: "14px", fontWeight: "600", color: "#FFFFFF" }}>{item.title}</div>
                      <div style={{ fontSize: "12px", color: "#64748B", marginTop: "2px" }}>{item.desc}</div>
                    </div>
                    <div style={{ color: "#22C55E" }}>
                      <Icons.Check />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAB 2: NEW NEST JOB WIZARD (STEPS 1 TO 5) */}
          {activeTab === "NewNest" && (
            <div>
              <div style={{ fontSize: "20px", fontWeight: "700", color: "#FFFFFF", marginBottom: "15px" }}>
                New Nest Job
              </div>

              {/* 5-Step Progress Bar */}
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: "25px", padding: "0 10px" }}>
                {[1, 2, 3, 4, 5].map((s) => {
                  const isDone = s < nestStep;
                  const isCurrent = s === nestStep;
                  return (
                    <React.Fragment key={s}>
                      <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
                        <div
                          style={{
                            width: "32px",
                            height: "32px",
                            borderRadius: "50%",
                            backgroundColor: isDone ? "#22C55E" : isCurrent ? "#FF5D1D" : "#1E293B",
                            color: "#FFFFFF",
                            display: "flex",
                            alignItems: "center",
                            justifyContent: "center",
                            fontWeight: "700",
                            fontSize: "14px",
                          }}
                        >
                          {isDone ? <Icons.Check /> : s}
                        </div>
                        <span style={{ fontSize: "10px", marginTop: "4px", color: isCurrent ? "#FF5D1D" : "#64748B" }}>
                          {["Machine", "Sheet", "Parts", "Optimize", "Result"][s - 1]}
                        </span>
                      </div>
                      {s < 5 && (
                        <div
                          style={{
                            flex: 1,
                            height: "2px",
                            backgroundColor: s < nestStep ? "#22C55E" : "#1E293B",
                            margin: "0 6px",
                            marginBottom: "14px",
                          }}
                        />
                      )}
                    </React.Fragment>
                  );
                })}
              </div>

              {/* STEP 1: SELECT MACHINE & MATERIAL */}
              {nestStep === 1 && (
                <div>
                  <div style={{ fontSize: "12px", fontWeight: "700", color: "#64748B", letterSpacing: "1px", marginBottom: "12px" }}>
                    SELECT MACHINE
                  </div>
                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px", marginBottom: "25px" }}>
                    {machines.map((m) => {
                      const isSelected = selectedMachine?.id === m.id;
                      return (
                        <div
                          key={m.id}
                          onClick={() => setSelectedMachine(m)}
                          style={{
                            backgroundColor: isSelected ? "#141D30" : "#161F33",
                            borderRadius: "14px",
                            padding: "14px",
                            cursor: "pointer",
                            border: isSelected ? "2px solid #FF5D1D" : "1px solid #202B42",
                          }}
                        >
                          <span
                            style={{
                              fontSize: "10px",
                              fontWeight: "700",
                              backgroundColor: "rgba(255, 93, 29, 0.2)",
                              color: "#FF5D1D",
                              padding: "3px 8px",
                              borderRadius: "6px",
                            }}
                          >
                            {m.machine_type}
                          </span>
                          <div style={{ fontSize: "15px", fontWeight: "700", color: "#FFFFFF", marginTop: "8px" }}>
                            {m.name}
                          </div>
                          <div style={{ fontSize: "12px", color: "#94A3B8", marginTop: "6px" }}>
                            {m.bed_width_mm}×{m.bed_height_mm} mm
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  <div style={{ fontSize: "12px", fontWeight: "700", color: "#64748B", letterSpacing: "1px", marginBottom: "12px" }}>
                    SELECT MATERIAL
                  </div>
                  <div style={{ display: "flex", gap: "10px", flexWrap: "wrap", marginBottom: "30px" }}>
                    {materials.map((mat) => {
                      const isSelected = selectedMaterial?.id === mat.id;
                      return (
                        <div
                          key={mat.id}
                          onClick={() => setSelectedMaterial(mat)}
                          style={{
                            backgroundColor: isSelected ? "#FF5D1D" : "#161F33",
                            color: isSelected ? "#FFFFFF" : "#94A3B8",
                            padding: "10px 16px",
                            borderRadius: "12px",
                            fontWeight: "600",
                            fontSize: "13px",
                            cursor: "pointer",
                            border: isSelected ? "none" : "1px solid #202B42",
                          }}
                        >
                          {mat.name} ({mat.thickness_mm}mm)
                        </div>
                      );
                    })}
                  </div>

                  <button
                    onClick={() => setNestStep(2)}
                    style={{
                      width: "100%",
                      backgroundColor: "#FF5D1D",
                      color: "#FFFFFF",
                      border: "none",
                      padding: "16px",
                      borderRadius: "14px",
                      fontWeight: "700",
                      fontSize: "15px",
                      cursor: "pointer",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      gap: "8px",
                    }}
                  >
                    Continue <Icons.ArrowRight />
                  </button>
                </div>
              )}

              {/* STEP 2: SHEET PHOTO & CV BOUNDARY ANALYSIS */}
              {nestStep === 2 && (
                <div>
                  <div style={{ fontSize: "12px", fontWeight: "700", color: "#64748B", letterSpacing: "1px", marginBottom: "8px" }}>
                    SHEET BOUNDARY & REMNANT DETECTION
                  </div>
                  <div style={{ fontSize: "13px", color: "#94A3B8", marginBottom: "15px" }}>
                    Photograph the sheet. Computer vision detects edges, cutouts, and usable area automatically.
                  </div>

                  <input
                    id="camera-file-input"
                    type="file"
                    accept="image/*"
                    capture="environment"
                    style={{ display: "none" }}
                    onChange={(e) => {
                      if (e.target.files && e.target.files[0]) {
                        handleUploadSheetPhoto(e.target.files[0]);
                      }
                    }}
                  />
                  <input
                    id="gallery-file-input"
                    type="file"
                    accept="image/*"
                    style={{ display: "none" }}
                    onChange={(e) => {
                      if (e.target.files && e.target.files[0]) {
                        handleUploadSheetPhoto(e.target.files[0]);
                      }
                    }}
                  />

                  {/* Photo Preview Box */}
                  <div
                    style={{
                      backgroundColor: "#161F33",
                      borderRadius: "16px",
                      border: "2px dashed #26334D",
                      height: "170px",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "center",
                      marginBottom: "15px",
                      color: "#64748B",
                      overflow: "hidden",
                    }}
                  >
                    {capturedImagePreview ? (
                      <img
                        src={capturedImagePreview}
                        alt="Sheet Capture Preview"
                        style={{ width: "100%", height: "100%", objectFit: "contain" }}
                      />
                    ) : (
                      <>
                        <Icons.Camera />
                        <span style={{ marginTop: "8px", fontSize: "13px" }}>No photo captured</span>
                      </>
                    )}
                  </div>

                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px", marginBottom: "25px" }}>
                    <button
                      onClick={startLiveCamera}
                      style={{
                        backgroundColor: "#161F33",
                        color: "#FFFFFF",
                        border: "1px solid #202B42",
                        padding: "12px",
                        borderRadius: "12px",
                        fontWeight: "600",
                        fontSize: "14px",
                        cursor: "pointer",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        gap: "8px",
                      }}
                    >
                      <Icons.Camera /> Live Camera
                    </button>
                    <button
                      onClick={() => document.getElementById("gallery-file-input").click()}
                      style={{
                        backgroundColor: "#161F33",
                        color: "#FFFFFF",
                        border: "1px solid #202B42",
                        padding: "12px",
                        borderRadius: "12px",
                        fontWeight: "600",
                        fontSize: "14px",
                        cursor: "pointer",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        gap: "8px",
                      }}
                    >
                      <Icons.Gallery /> Gallery
                    </button>
                  </div>

                  {/* Manual Dimensions Input */}
                  <div style={{ fontSize: "12px", fontWeight: "700", color: "#64748B", letterSpacing: "1px", marginBottom: "12px" }}>
                    SHEET DIMENSIONS (MM)
                  </div>
                  <div style={{ display: "flex", alignItems: "center", gap: "10px", marginBottom: "30px" }}>
                    <div style={{ flex: 1, backgroundColor: "#161F33", borderRadius: "12px", padding: "10px 14px", border: "1px solid #202B42" }}>
                      <div style={{ fontSize: "11px", color: "#64748B" }}>Width (mm)</div>
                      <input
                        type="number"
                        value={sheetWidth}
                        onChange={(e) => setSheetWidth(e.target.value)}
                        style={{ width: "100%", background: "none", border: "none", color: "#FFF", fontSize: "16px", fontWeight: "700", outline: "none" }}
                      />
                    </div>
                    <span style={{ color: "#64748B", fontWeight: "700" }}>×</span>
                    <div style={{ flex: 1, backgroundColor: "#161F33", borderRadius: "12px", padding: "10px 14px", border: "1px solid #202B42" }}>
                      <div style={{ fontSize: "11px", color: "#64748B" }}>Height (mm)</div>
                      <input
                        type="number"
                        value={sheetHeight}
                        onChange={(e) => setSheetHeight(e.target.value)}
                        style={{ width: "100%", background: "none", border: "none", color: "#FFF", fontSize: "16px", fontWeight: "700", outline: "none" }}
                      />
                    </div>
                  </div>

                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
                    <button
                      onClick={() => setNestStep(1)}
                      style={{
                        backgroundColor: "#161F33",
                        color: "#FFFFFF",
                        border: "1px solid #202B42",
                        padding: "16px",
                        borderRadius: "14px",
                        fontWeight: "700",
                        fontSize: "14px",
                        cursor: "pointer",
                      }}
                    >
                      Back
                    </button>
                    <button
                      onClick={handleSheetConfirm}
                      style={{
                        backgroundColor: "#FF5D1D",
                        color: "#FFFFFF",
                        border: "none",
                        padding: "16px",
                        borderRadius: "14px",
                        fontWeight: "700",
                        fontSize: "14px",
                        cursor: "pointer",
                      }}
                    >
                      {loading ? "Analyzing..." : "Continue"}
                    </button>
                  </div>
                </div>
              )}

              {/* STEP 3: PARTS & DXF IMPORT */}
              {nestStep === 3 && (
                <div>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "12px" }}>
                    <div style={{ fontSize: "12px", fontWeight: "700", color: "#64748B", letterSpacing: "1px" }}>
                      SELECT PARTS & QUANTITIES
                    </div>
                    <span onClick={() => handleFillAll(4)} style={{ fontSize: "12px", color: "#FF5D1D", fontWeight: "700", cursor: "pointer" }}>
                      Set 4×
                    </span>
                  </div>

                  <input
                    id="dxf-file-input"
                    type="file"
                    accept=".dxf"
                    style={{ display: "none" }}
                    onChange={(e) => {
                      if (e.target.files && e.target.files[0]) {
                        handleDXFUpload(e.target.files[0]);
                      }
                    }}
                  />

                  <button
                    onClick={() => document.getElementById("dxf-file-input").click()}
                    style={{
                      width: "100%",
                      backgroundColor: "#161F33",
                      color: "#38BDF8",
                      border: "1px dashed #38BDF8",
                      padding: "12px",
                      borderRadius: "12px",
                      fontWeight: "700",
                      fontSize: "13px",
                      cursor: "pointer",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      gap: "8px",
                      marginBottom: "15px",
                    }}
                  >
                    <Icons.Upload /> Upload New CAD / DXF File
                  </button>

                  <div style={{ display: "flex", flexDirection: "column", gap: "10px", marginBottom: "25px" }}>
                    {parts.map((p, idx) => {
                      const qty = quantities[p.id] || 0;
                      const c = partColors[idx % partColors.length];
                      return (
                        <div
                          key={p.id}
                          style={{
                            backgroundColor: "#161F33",
                            borderRadius: "14px",
                            padding: "12px 16px",
                            display: "flex",
                            alignItems: "center",
                            justifyContent: "space-between",
                            border: "1px solid #202B42",
                          }}
                        >
                          <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
                            <div style={{ width: "16px", height: "16px", borderRadius: "4px", backgroundColor: c }} />
                            <div>
                              <div style={{ fontSize: "14px", fontWeight: "700", color: "#FFFFFF" }}>{p.name}</div>
                              <div style={{ fontSize: "11px", color: "#64748B" }}>
                                {p.width_mm}×{p.height_mm} mm
                              </div>
                            </div>
                          </div>

                          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
                            <button
                              onClick={() => handleQtyChange(p.id, -1)}
                              style={{
                                width: "30px",
                                height: "30px",
                                borderRadius: "8px",
                                backgroundColor: "#1E293B",
                                border: "none",
                                color: "#FFF",
                                fontWeight: "700",
                                cursor: "pointer",
                              }}
                            >
                              −
                            </button>
                            <span style={{ width: "24px", textAlign: "center", fontWeight: "700", fontSize: "14px", color: "#FFF" }}>
                              {qty}
                            </span>
                            <button
                              onClick={() => handleQtyChange(p.id, 1)}
                              style={{
                                width: "30px",
                                height: "30px",
                                borderRadius: "8px",
                                backgroundColor: "#FF5D1D",
                                border: "none",
                                color: "#FFF",
                                fontWeight: "700",
                                cursor: "pointer",
                              }}
                            >
                              +
                            </button>
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
                    <button
                      onClick={() => setNestStep(2)}
                      style={{
                        backgroundColor: "#161F33",
                        color: "#FFFFFF",
                        border: "1px solid #202B42",
                        padding: "16px",
                        borderRadius: "14px",
                        fontWeight: "700",
                        fontSize: "14px",
                        cursor: "pointer",
                      }}
                    >
                      Back
                    </button>
                    <button
                      onClick={() => setNestStep(4)}
                      style={{
                        backgroundColor: "#FF5D1D",
                        color: "#FFFFFF",
                        border: "none",
                        padding: "16px",
                        borderRadius: "14px",
                        fontWeight: "700",
                        fontSize: "14px",
                        cursor: "pointer",
                      }}
                    >
                      Continue
                    </button>
                  </div>
                </div>
              )}

              {/* STEP 4: OPTIMIZE CONFIG */}
              {nestStep === 4 && (
                <div>
                  <div style={{ fontSize: "12px", fontWeight: "700", color: "#64748B", letterSpacing: "1px", marginBottom: "12px" }}>
                    OPTIMIZATION OBJECTIVE
                  </div>

                  <div style={{ display: "flex", flexDirection: "column", gap: "10px", marginBottom: "25px" }}>
                    {[
                      { id: "MAXIMIZE_PARTS", title: "Maximize Parts", desc: "Fit as many parts as possible on sheet" },
                      { id: "MINIMIZE_WASTE", title: "Minimize Waste", desc: "Reduce scrap area and material cost" },
                      { id: "PRIORITY_FIRST", title: "Priority First", desc: "Complete urgent parts first" },
                    ].map((opt) => {
                      const isSelected = objective === opt.id;
                      return (
                        <div
                          key={opt.id}
                          onClick={() => setObjective(opt.id)}
                          style={{
                            backgroundColor: isSelected ? "#141D30" : "#161F33",
                            borderRadius: "14px",
                            padding: "14px 16px",
                            cursor: "pointer",
                            border: isSelected ? "2px solid #FF5D1D" : "1px solid #202B42",
                            display: "flex",
                            alignItems: "center",
                            gap: "14px",
                          }}
                        >
                          <div
                            style={{
                              width: "20px",
                              height: "20px",
                              borderRadius: "50%",
                              border: isSelected ? "6px solid #FF5D1D" : "2px solid #64748B",
                              backgroundColor: "#0F1626",
                            }}
                          />
                          <div>
                            <div style={{ fontSize: "15px", fontWeight: "700", color: "#FFFFFF" }}>{opt.title}</div>
                            <div style={{ fontSize: "12px", color: "#64748B", marginTop: "2px" }}>{opt.desc}</div>
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  <div style={{ fontSize: "12px", fontWeight: "700", color: "#64748B", letterSpacing: "1px", marginBottom: "12px" }}>
                    CUTTING PARAMETERS
                  </div>
                  <div style={{ backgroundColor: "#161F33", borderRadius: "14px", padding: "16px", border: "1px solid #202B42", marginBottom: "30px" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "15px" }}>
                      <div>
                        <div style={{ fontSize: "14px", fontWeight: "700", color: "#FFF" }}>Kerf Width</div>
                        <div style={{ fontSize: "11px", color: "#64748B" }}>Laser beam kerf offset</div>
                      </div>
                      <div style={{ display: "flex", alignItems: "center", gap: "6px" }}>
                        <input
                          type="number"
                          step="0.05"
                          value={kerfMm}
                          onChange={(e) => setKerfMm(e.target.value)}
                          style={{
                            width: "50px",
                            backgroundColor: "#0F1626",
                            color: "#FFF",
                            border: "1px solid #202B42",
                            borderRadius: "8px",
                            padding: "6px",
                            textAlign: "center",
                            fontWeight: "700",
                          }}
                        />
                        <span style={{ fontSize: "12px", color: "#64748B" }}>mm</span>
                      </div>
                    </div>

                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <div>
                        <div style={{ fontSize: "14px", fontWeight: "700", color: "#FFF" }}>Allow Rotation</div>
                        <div style={{ fontSize: "11px", color: "#64748B" }}>Rotate parts for tighter packing</div>
                      </div>
                      <input
                        type="checkbox"
                        checked={allowRotation}
                        onChange={(e) => setAllowRotation(e.target.checked)}
                        style={{ width: "20px", height: "20px", accentColor: "#FF5D1D", cursor: "pointer" }}
                      />
                    </div>
                  </div>

                  <button
                    onClick={handleRunOptimization}
                    style={{
                      width: "100%",
                      backgroundColor: "#FF5D1D",
                      color: "#FFFFFF",
                      border: "none",
                      padding: "16px",
                      borderRadius: "14px",
                      fontWeight: "700",
                      fontSize: "16px",
                      cursor: "pointer",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      gap: "8px",
                      marginBottom: "12px",
                      boxShadow: "0 8px 20px rgba(255, 93, 29, 0.4)",
                    }}
                  >
                    <Icons.Zap /> {loading ? "Optimizing Layout..." : "Run AI Optimization"}
                  </button>
                  <button
                    onClick={() => setNestStep(3)}
                    style={{
                      width: "100%",
                      backgroundColor: "#161F33",
                      color: "#FFFFFF",
                      border: "1px solid #202B42",
                      padding: "14px",
                      borderRadius: "14px",
                      fontWeight: "700",
                      fontSize: "14px",
                      cursor: "pointer",
                    }}
                  >
                    Back
                  </button>
                </div>
              )}

              {/* STEP 5: RESULTS & INTERACTIVE SVG NEST PREVIEW */}
              {nestStep === 5 && activeJob?.result && (
                <div>
                  {/* Before / After Comparison Toggle Header */}
                  <div style={{ display: "flex", backgroundColor: "#161F33", borderRadius: "12px", padding: "4px", marginBottom: "15px" }}>
                    <button
                      onClick={() => setLayoutViewMode("OPTIMIZED")}
                      style={{
                        flex: 1,
                        padding: "10px",
                        borderRadius: "10px",
                        border: "none",
                        backgroundColor: layoutViewMode === "OPTIMIZED" ? "#FF5D1D" : "transparent",
                        color: "#FFF",
                        fontWeight: "700",
                        fontSize: "13px",
                        cursor: "pointer",
                      }}
                    >
                      LaserNest AI ({activeJob.result.utilization_percent}% Yield)
                    </button>
                    <button
                      onClick={() => setLayoutViewMode("BASELINE")}
                      style={{
                        flex: 1,
                        padding: "10px",
                        borderRadius: "10px",
                        border: "none",
                        backgroundColor: layoutViewMode === "BASELINE" ? "#334155" : "transparent",
                        color: "#94A3B8",
                        fontWeight: "700",
                        fontSize: "13px",
                        cursor: "pointer",
                      }}
                    >
                      Naive Baseline
                    </button>
                  </div>

                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "10px", marginBottom: "15px" }}>
                    <div style={{ backgroundColor: "#161F33", padding: "14px", borderRadius: "12px" }}>
                      <div style={{ fontSize: "11px", color: "#64748B" }}>Material Yield</div>
                      <div style={{ fontSize: "22px", fontWeight: "800", color: "#22C55E", marginTop: "4px" }}>
                        {layoutViewMode === "OPTIMIZED" ? `${activeJob.result.utilization_percent}%` : "65.0%"}
                      </div>
                    </div>
                    <div style={{ backgroundColor: "#161F33", padding: "14px", borderRadius: "12px" }}>
                      <div style={{ fontSize: "11px", color: "#64748B" }}>Scrap %</div>
                      <div style={{ fontSize: "22px", fontWeight: "800", color: "#EAB308", marginTop: "4px" }}>
                        {layoutViewMode === "OPTIMIZED" ? `${activeJob.result.scrap_percent}%` : "35.0%"}
                      </div>
                    </div>
                  </div>

                  {/* SVG Rendered Nesting Layout */}
                  <div style={{ backgroundColor: "#161F33", padding: "14px", borderRadius: "16px", marginBottom: "15px" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "10px" }}>
                      <div style={{ fontSize: "14px", fontWeight: "700", color: "#FFF" }}>
                        Visual Blueprint Preview
                      </div>
                      {selectedPartIdx !== null && (
                        <button
                          onClick={handleRotateSelectedPart}
                          style={{
                            backgroundColor: "#FF5D1D",
                            color: "#FFF",
                            border: "none",
                            padding: "6px 12px",
                            borderRadius: "8px",
                            fontSize: "12px",
                            fontWeight: "700",
                            cursor: "pointer",
                            display: "flex",
                            alignItems: "center",
                            gap: "6px",
                          }}
                        >
                          <Icons.Rotate /> Rotate 90°
                        </button>
                      )}
                    </div>

                    {validationMsg && (
                      <div
                        style={{
                          padding: "8px 12px",
                          borderRadius: "8px",
                          fontSize: "12px",
                          fontWeight: "700",
                          marginBottom: "10px",
                          backgroundColor: validationMsg.type === "success" ? "rgba(34, 197, 94, 0.2)" : "rgba(239, 68, 68, 0.2)",
                          color: validationMsg.type === "success" ? "#22C55E" : "#EF4444",
                        }}
                      >
                        {validationMsg.text}
                      </div>
                    )}

                    <div style={{ backgroundColor: "#020617", borderRadius: "10px", padding: "10px", display: "flex", justifyContent: "center" }}>
                      <svg width="380" height={(sheetHeight / sheetWidth) * 380} viewBox={`0 0 ${svgW} ${svgH}`}>
                        <rect x="0" y="0" width={svgW} height={svgH} fill="#161F33" stroke="#FF5D1D" strokeWidth="2" />
                        {layout.map((item, idx) => {
                          const isSelected = selectedPartIdx === idx;
                          const c = partColors[idx % partColors.length];
                          const outerPts = item.geometry?.outer || [];
                          const ptsStr = outerPts
                            .map((p) => {
                              const rad = (item.rotation * Math.PI) / 180;
                              const rx = p[0] * Math.cos(rad) - p[1] * Math.sin(rad);
                              const ry = p[0] * Math.sin(rad) + p[1] * Math.cos(rad);
                              const px = (item.x + rx) * scaleX;
                              const py = (item.y + ry) * scaleY;
                              return `${px},${py}`;
                            })
                            .join(" ");
                          return (
                            <polygon
                              key={idx}
                              points={ptsStr}
                              fill={c}
                              fillOpacity={isSelected ? "1.0" : "0.8"}
                              stroke={isSelected ? "#FF5D1D" : "#FFFFFF"}
                              strokeWidth={isSelected ? "2.5" : "1"}
                              style={{ cursor: "pointer" }}
                              onClick={() => setSelectedPartIdx(idx)}
                            />
                          );
                        })}
                      </svg>
                    </div>
                  </div>

                  {/* Industrial Downloads Direct Triggers */}
                  <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
                    <button
                      onClick={handleDownloadDXF}
                      style={{
                        backgroundColor: "#22C55E",
                        color: "#FFF",
                        padding: "14px",
                        borderRadius: "12px",
                        border: "none",
                        fontWeight: "700",
                        fontSize: "14px",
                        cursor: "pointer",
                        width: "100%",
                      }}
                    >
                      Download Industrial DXF Layout
                    </button>
                    <button
                      onClick={handleDownloadPDF}
                      style={{
                        backgroundColor: "#2563EB",
                        color: "#FFF",
                        padding: "14px",
                        borderRadius: "12px",
                        border: "none",
                        fontWeight: "700",
                        fontSize: "14px",
                        cursor: "pointer",
                        width: "100%",
                      }}
                    >
                      Download PDF Analytics Report
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* TAB 3: HISTORY */}
          {activeTab === "History" && (
            <div>
              <div style={{ fontSize: "20px", fontWeight: "700", color: "#FFFFFF", marginBottom: "15px" }}>
                Job History
              </div>
              {historyJobs.length === 0 ? (
                <div style={{ backgroundColor: "#161F33", padding: "30px", borderRadius: "16px", textAlign: "center", color: "#64748B" }}>
                  No historical jobs stored in database.
                </div>
              ) : (
                historyJobs.map((j) => (
                  <div key={j.id} style={{ backgroundColor: "#161F33", borderRadius: "14px", padding: "16px", marginBottom: "12px", border: "1px solid #202B42" }}>
                    <div style={{ display: "flex", justifyContent: "space-between" }}>
                      <span style={{ fontSize: "14px", fontWeight: "700", color: "#FFF" }}>Job #{j.id.slice(0, 8)}</span>
                      <span style={{ fontSize: "12px", color: j.status === "COMPLETED" ? "#22C55E" : "#EAB308", fontWeight: "700" }}>
                        {j.status}
                      </span>
                    </div>
                    <div style={{ fontSize: "12px", color: "#64748B", marginTop: "4px" }}>
                      Objective: {j.objective} · Kerf: {j.kerf_mm}mm
                    </div>
                    {j.result && (
                      <div style={{ display: "flex", gap: "10px", marginTop: "10px" }}>
                        <button
                          onClick={() => window.open(exportService.getDXFUrl(j.id), "_blank")}
                          style={{ backgroundColor: "#22C55E", color: "#FFF", border: "none", padding: "6px 12px", borderRadius: "6px", fontSize: "12px", fontWeight: "700", cursor: "pointer" }}
                        >
                          DXF
                        </button>
                        <button
                          onClick={() => window.open(exportService.getPDFUrl(j.id), "_blank")}
                          style={{ backgroundColor: "#2563EB", color: "#FFF", border: "none", padding: "6px 12px", borderRadius: "6px", fontSize: "12px", fontWeight: "700", cursor: "pointer" }}
                        >
                          PDF
                        </button>
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          )}

          {/* TAB 4: ANALYTICS */}
          {activeTab === "Analytics" && (
            <div>
              <div style={{ fontSize: "20px", fontWeight: "700", color: "#FFFFFF", marginBottom: "15px" }}>
                Enterprise Analytics
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
                <div style={{ backgroundColor: "#161F33", padding: "16px", borderRadius: "14px" }}>
                  <div style={{ fontSize: "12px", color: "#64748B" }}>Avg Yield</div>
                  <div style={{ fontSize: "24px", fontWeight: "800", color: "#22C55E", marginTop: "4px" }}>
                    {summary?.avg_utilization ?? 0}%
                  </div>
                </div>
                <div style={{ backgroundColor: "#161F33", padding: "16px", borderRadius: "14px" }}>
                  <div style={{ fontSize: "12px", color: "#64748B" }}>Cost Saved</div>
                  <div style={{ fontSize: "24px", fontWeight: "800", color: "#38BDF8", marginTop: "4px" }}>
                    ₹{summary?.total_cost_saved_inr ?? 0}
                  </div>
                </div>
              </div>
            </div>
          )}

        </div>

        {/* BOTTOM TAB BAR */}
        <div
          style={{
            position: "absolute",
            bottom: 0,
            left: 0,
            right: 0,
            height: "75px",
            backgroundColor: "#0B0F19",
            borderTop: "1px solid #1E293B",
            display: "flex",
            justifyContent: "space-around",
            alignItems: "center",
            padding: "0 10px",
          }}
        >
          <div
            onClick={() => setActiveTab("Dashboard")}
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: "4px",
              color: activeTab === "Dashboard" ? "#FF5D1D" : "#64748B",
              cursor: "pointer",
            }}
          >
            <Icons.Home />
            <span style={{ fontSize: "11px", fontWeight: "600" }}>Dashboard</span>
          </div>

          <div
            onClick={() => {
              setActiveTab("NewNest");
              setNestStep(1);
            }}
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: "4px",
              marginTop: "-25px",
              cursor: "pointer",
            }}
          >
            <div
              style={{
                width: "52px",
                height: "52px",
                borderRadius: "50%",
                backgroundColor: "#FF5D1D",
                color: "#FFFFFF",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                boxShadow: "0 6px 20px rgba(255, 93, 29, 0.5)",
              }}
            >
              <Icons.Plus />
            </div>
            <span style={{ fontSize: "11px", fontWeight: "600", color: activeTab === "NewNest" ? "#FF5D1D" : "#64748B" }}>
              New Nest
            </span>
          </div>

          <div
            onClick={() => setActiveTab("History")}
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: "4px",
              color: activeTab === "History" ? "#FF5D1D" : "#64748B",
              cursor: "pointer",
            }}
          >
            <Icons.History />
            <span style={{ fontSize: "11px", fontWeight: "600" }}>History</span>
          </div>

          <div
            onClick={() => setActiveTab("Analytics")}
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: "4px",
              color: activeTab === "Analytics" ? "#FF5D1D" : "#64748B",
              cursor: "pointer",
            }}
          >
            <Icons.Analytics />
            <span style={{ fontSize: "11px", fontWeight: "600" }}>Analytics</span>
          </div>
        </div>

      </div>

      {/* HTML5 Live Video Stream Modal */}
      {showCameraModal && (
        <div
          style={{
            position: "fixed",
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: "rgba(0,0,0,0.9)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            zIndex: 9999,
          }}
        >
          <video ref={videoRef} autoPlay playsInline style={{ width: "90%", maxWidth: "440px", borderRadius: "16px" }} />
          <div style={{ display: "flex", gap: "15px", marginTop: "20px" }}>
            <button
              onClick={captureCameraFrame}
              style={{ backgroundColor: "#FF5D1D", color: "#FFF", border: "none", padding: "14px 28px", borderRadius: "12px", fontWeight: "700", cursor: "pointer" }}
            >
              Capture Frame
            </button>
            <button
              onClick={stopLiveCamera}
              style={{ backgroundColor: "#334155", color: "#FFF", border: "none", padding: "14px 20px", borderRadius: "12px", fontWeight: "700", cursor: "pointer" }}
            >
              Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
