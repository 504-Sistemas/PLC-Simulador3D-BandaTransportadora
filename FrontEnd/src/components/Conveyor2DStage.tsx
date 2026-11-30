import type { ConveyorPlcState } from '../hooks/usePlcSignalR';
import type { AnimatedPiece } from '../types/simulation';

interface Conveyor2DStageProps {
  plcState: ConveyorPlcState | null;
  piece: AnimatedPiece | null;
  sensorI3Active: boolean;
  sensorI4Active: boolean;
  sensorI5Active: boolean;
}

function formatCounter(val: number): string {
  return String(val).padStart(4, '0');
}

export function Conveyor2DStage({
  plcState,
  piece,
  sensorI3Active,
  sensorI4Active,
  sensorI5Active,
}: Conveyor2DStageProps) {
  return (
    <div className="cad-viewport">
      <div className="cad-scale-ruler">
        <span>X: 0 mm [ZONA CARGA]</span>
        <span>X: 450 mm [S_PRESENCIA / I3]</span>
        <span>X: 1150 mm [S_TIPO_A / I4 / ACT_DESV_A Q2]</span>
        <span>X: 1800 mm [S_TIPO_B / I5 / ACT_DESV_B Q3]</span>
        <span>X: 2400 mm [COLA / DESCARGA]</span>
      </div>

      {/* Haces de luz óptica de los sensores */}
      <div className={`laser-beam ${sensorI3Active ? 'tripped' : ''}`} style={{ left: '18%' }} />
      <div className={`laser-beam ${sensorI4Active ? 'tripped' : ''}`} style={{ left: '48%' }} />
      <div className={`laser-beam ${sensorI5Active ? 'tripped' : ''}`} style={{ left: '74%' }} />

      {/* Actuador Neumático A (Q2) */}
      <div className="pneumatic-actuator" style={{ left: 'calc(48% - 74px)' }}>
        <div className={`cylinder-housing ${plcState?.q2_DesviadorCarrilA ? 'energized' : ''}`}>
          <span className="cyl-tag">ACT_DESV_A [Q2]</span>
          <span className="cyl-sub">FESTO DSNU-25 // CARRIL A</span>
        </div>
        <div className={`piston-shaft ${plcState?.q2_DesviadorCarrilA ? 'extended' : ''}`} />
        <div className="pusher-blade" />
      </div>

      {/* Actuador Neumático B (Q3) */}
      <div className="pneumatic-actuator" style={{ left: 'calc(74% - 74px)' }}>
        <div className={`cylinder-housing ${plcState?.q3_DesviadorCarrilB ? 'energized' : ''}`}>
          <span className="cyl-tag">ACT_DESV_B [Q3]</span>
          <span className="cyl-sub">FESTO DSNU-25 // CARRIL B</span>
        </div>
        <div className={`piston-shaft ${plcState?.q3_DesviadorCarrilB ? 'extended' : ''}`} />
        <div className="pusher-blade" />
      </div>

      {/* Motor Motriz Izquierdo (M1 / Q1) */}
      <div className="roller-housing drive-left">
        <div className={`roller-wheel ${plcState?.q1_MotorBanda ? 'spinning' : ''}`} />
        <span className="motor-tag">MOTOR_BANDA [Q1]</span>
      </div>

      {/* Rodillo Tensor Derecho */}
      <div className="roller-housing idler-right">
        <div className={`roller-wheel ${plcState?.q1_MotorBanda ? 'spinning' : ''}`} />
        <span className="motor-tag">IDLER</span>
      </div>

      {/* Estructura de la Banda Transportadora */}
      <div className="conveyor-frame">
        <div className={`belt-surface ${plcState?.q1_MotorBanda ? 'running' : ''}`} />
      </div>

      {/* Pieza Industrial en Tránsito */}
      {piece && (
        <div
          className={`industrial-part cat-${piece.category} ${
            piece.willJam && piece.xPercent >= 33 ? 'jammed' : ''
          }`}
          style={{
            left: `calc(${piece.xPercent}% - 27px)`,
            top: `${145 + piece.yOffset}px`,
          }}
        >
          <span className="part-code">
            {piece.willJam && piece.xPercent >= 33 ? 'ERR-JAM' : `LOTE-${piece.category}`}
          </span>
          <span className="part-spec">
            {piece.category === 'A' ? 'METAL 80mm' : 'POLY 50mm'}
          </span>
        </div>
      )}

      {/* Sensores Fotoeléctricos Inferiores */}
      <div className="photo-sensor" style={{ left: '18%' }}>
        <span className={`sensor-lamp ${sensorI3Active ? 'on' : ''}`} />
        <span>S_PRESENCIA [I3]</span>
      </div>

      <div className="photo-sensor" style={{ left: '48%' }}>
        <span className={`sensor-lamp ${sensorI4Active ? 'on' : ''}`} />
        <span>S_TIPO_A [I4]</span>
      </div>

      <div className="photo-sensor" style={{ left: '74%' }}>
        <span className={`sensor-lamp ${sensorI5Active ? 'on' : ''}`} />
        <span>S_TIPO_B [I5]</span>
      </div>

      {/* Tolva / Carril de Descarga A */}
      <div className="discharge-chute chute-a" style={{ left: 'calc(48% - 98px)' }}>
        <div className="chute-header">
          <span>CARRIL A // CAT-A</span>
          <span>CONTADOR C1</span>
        </div>
        <div className="lcd-counter-display">
          <span className="lcd-label">UNIDADES</span>
          <span className="lcd-digits">{formatCounter(plcState?.contadorCategoriaA ?? 0)}</span>
        </div>
      </div>

      {/* Tolva / Carril de Descarga B */}
      <div className="discharge-chute chute-b" style={{ left: 'calc(74% - 98px)' }}>
        <div className="chute-header">
          <span>CARRIL B // CAT-B</span>
          <span>CONTADOR C2</span>
        </div>
        <div className="lcd-counter-display">
          <span className="lcd-label">UNIDADES</span>
          <span className="lcd-digits">{formatCounter(plcState?.contadorCategoriaB ?? 0)}</span>
        </div>
      </div>
    </div>
  );
}
