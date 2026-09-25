from .joint_angles import (
    calculate_joint_angle_with_confidence,
    calculate_2d_joint_angle,

    calculate_hip_flexion_with_confidence,
    calculate_shoulder_elevation_with_confidence,
    calculate_ankle_angle_with_confidence,

    calculate_2d_hip_flexion,
    calculate_2d_shoulder_elevation,
    calculate_2d_ankle_angle,
)

from .view_assessment import ViewAssessment


class MMXEngine:
    """
    Central biomechanics engine for MMX.

    Supports:

        3D world-landmark measurements
        2D image-landmark measurements

    Joint-specific anatomical metrics:

        Knee      -> knee flexion
        Elbow     -> elbow flexion
        Hip       -> hip flexion
        Shoulder  -> shoulder elevation
        Ankle     -> ankle geometric angle

    Total:

        10 joints

    CLINICAL SCOPE (IMPORTANT):
    This engine computes camera-based geometric and
    anatomically-informed *estimates*, not medical-grade
    measurements. Detection confidence (landmark visibility)
    is separate from geometric validity (is the triangle
    well-formed), which is separate from movement validity
    (does this look like a plausible human pose), which is
    separate from clinical validity (has this been validated
    against a goniometer / clinician for this specific joint
    and population). Only the first two are currently checked
    in code. In particular:
      - hip_flexion is a trunk-thigh proxy, not a pelvis-
        referenced clinical hip angle (see joint_angles.py).
      - shoulder_elevation collapses flexion/abduction/plane
        into one scalar (see joint_angles.py).
      - ankle_geometric_angle is NOT dorsiflexion/
        plantarflexion until a neutral-calibration step exists;
        geometric_angle and flexion_angle are intentionally
        identical for ankles today.
    This system is a rehabilitation-assistance tool, not a
    diagnostic medical device, and should not be described as
    "clinically accurate" on the strength of the geometry alone.
    """

    def __init__(
        self,
        min_visibility=0.60
    ):

        self.min_visibility = min_visibility

        self.view_assessment = ViewAssessment()

    # ========================================================
    # MAIN PROCESSING FUNCTION
    # ========================================================

    def process_landmarks(
        self,
        landmarks,
        image_landmarks=None
    ):
        """
        Process one complete MediaPipe pose.

        Parameters
        ----------
        landmarks :
            MediaPipe world landmarks.

        image_landmarks :
            MediaPipe image-space landmarks.

        Returns
        -------
        dict
            Standardized MMX engine result.
        """

        # ----------------------------------------------------
        # BASIC VALIDATION
        # ----------------------------------------------------

        if landmarks is None:

            return {
                "valid": False,
                "reason": "No landmarks detected",
                "joints": {}
            }

        if len(landmarks) < 33:

            return {
                "valid": False,
                "reason": "Incomplete landmark set",
                "joints": {}
            }

        # ====================================================
        # VIEW ASSESSMENT
        # ====================================================

        view_result = self.view_assessment.assess(
            landmarks
        )

        # ====================================================
        # 3D JOINT CALCULATIONS
        # ====================================================

        # ----------------------------------------------------
        # KNEES
        #
        # Hip -> Knee -> Ankle
        #
        # Metric:
        #     knee flexion
        # ----------------------------------------------------

        left_knee_3d = (
            calculate_joint_angle_with_confidence(
                landmarks[23],
                landmarks[25],
                landmarks[27],
                self.min_visibility
            )
        )

        right_knee_3d = (
            calculate_joint_angle_with_confidence(
                landmarks[24],
                landmarks[26],
                landmarks[28],
                self.min_visibility
            )
        )

        # ----------------------------------------------------
        # HIPS
        #
        # Shoulder -> Hip -> Knee
        #
        # Metric:
        #     hip flexion
        # ----------------------------------------------------

        left_hip_3d = (
            calculate_hip_flexion_with_confidence(
                landmarks[11],
                landmarks[23],
                landmarks[25],
                self.min_visibility
            )
        )

        right_hip_3d = (
            calculate_hip_flexion_with_confidence(
                landmarks[12],
                landmarks[24],
                landmarks[26],
                self.min_visibility
            )
        )

        # ----------------------------------------------------
        # ELBOWS
        #
        # Shoulder -> Elbow -> Wrist
        #
        # Metric:
        #     elbow flexion
        # ----------------------------------------------------

        left_elbow_3d = (
            calculate_joint_angle_with_confidence(
                landmarks[11],
                landmarks[13],
                landmarks[15],
                self.min_visibility
            )
        )

        right_elbow_3d = (
            calculate_joint_angle_with_confidence(
                landmarks[12],
                landmarks[14],
                landmarks[16],
                self.min_visibility
            )
        )

        # ----------------------------------------------------
        # SHOULDERS
        #
        # Hip -> Shoulder -> Elbow
        #
        # Metric:
        #     shoulder elevation
        #
        # 0°   = arm alongside body
        # 90°  = arm approximately horizontal
        # 180° = arm overhead
        # ----------------------------------------------------

        left_shoulder_3d = (
            calculate_shoulder_elevation_with_confidence(
                landmarks[23],
                landmarks[11],
                landmarks[13],
                self.min_visibility
            )
        )

        right_shoulder_3d = (
            calculate_shoulder_elevation_with_confidence(
                landmarks[24],
                landmarks[12],
                landmarks[14],
                self.min_visibility
            )
        )

        # ----------------------------------------------------
        # ANKLES
        #
        # Knee -> Ankle -> Foot Index
        #
        # Metric:
        #     ankle geometric angle
        #
        # IMPORTANT:
        # This is NOT yet dorsiflexion/plantarflexion.
        # Neutral calibration will later convert this
        # measurement into movement relative to neutral.
        # ----------------------------------------------------

        left_ankle_3d = (
            calculate_ankle_angle_with_confidence(
                landmarks[25],
                landmarks[27],
                landmarks[31],
                self.min_visibility
            )
        )

        right_ankle_3d = (
            calculate_ankle_angle_with_confidence(
                landmarks[26],
                landmarks[28],
                landmarks[32],
                self.min_visibility
            )
        )

        # ====================================================
        # CREATE STANDARDIZED JOINT RESULTS
        # ====================================================

        joints = {

            "left_knee":
                self._create_joint_result(
                    left_knee_3d,
                    joint_type="knee",
                    metric_type="knee_flexion"
                ),

            "right_knee":
                self._create_joint_result(
                    right_knee_3d,
                    joint_type="knee",
                    metric_type="knee_flexion"
                ),

            "left_hip":
                self._create_joint_result(
                    left_hip_3d,
                    joint_type="hip",
                    metric_type="hip_flexion"
                ),

            "right_hip":
                self._create_joint_result(
                    right_hip_3d,
                    joint_type="hip",
                    metric_type="hip_flexion"
                ),

            "left_elbow":
                self._create_joint_result(
                    left_elbow_3d,
                    joint_type="elbow",
                    metric_type="elbow_flexion"
                ),

            "right_elbow":
                self._create_joint_result(
                    right_elbow_3d,
                    joint_type="elbow",
                    metric_type="elbow_flexion"
                ),

            "left_shoulder":
                self._create_joint_result(
                    left_shoulder_3d,
                    joint_type="shoulder",
                    metric_type="shoulder_elevation"
                ),

            "right_shoulder":
                self._create_joint_result(
                    right_shoulder_3d,
                    joint_type="shoulder",
                    metric_type="shoulder_elevation"
                ),

            "left_ankle":
                self._create_joint_result(
                    left_ankle_3d,
                    joint_type="ankle",
                    metric_type="ankle_geometric_angle"
                ),

            "right_ankle":
                self._create_joint_result(
                    right_ankle_3d,
                    joint_type="ankle",
                    metric_type="ankle_geometric_angle"
                )
        }

        # ====================================================
        # OPTIONAL 2D MEASUREMENTS
        # ====================================================

        if image_landmarks is not None:

            if len(image_landmarks) >= 33:

                self._add_2d_measurements(
                    joints,
                    image_landmarks
                )

        # ====================================================
        # FRAME VALIDITY
        # ====================================================

        valid_joints = [
            joint["valid"]
            for joint in joints.values()
        ]

        frame_valid = any(
            valid_joints
        )

        return {
            "valid": frame_valid,

            "reason": (
                None
                if frame_valid
                else "Insufficient landmark confidence"
            ),

            "view" : view_result ,

            "joints": joints
        }

    # ========================================================
    # ADD 2D MEASUREMENTS
    # ========================================================

    def _add_2d_measurements(
        self,
        joints,
        image_landmarks
    ):
        """
        Add anatomically interpreted 2D measurements.

        The 3D measurements are not modified.
        """

        # ----------------------------------------------------
        # KNEES
        # ----------------------------------------------------

        self._add_2d_joint(
            joints["left_knee"],
            image_landmarks[23],
            image_landmarks[25],
            image_landmarks[27],
            metric_type="knee_flexion"
        )

        self._add_2d_joint(
            joints["right_knee"],
            image_landmarks[24],
            image_landmarks[26],
            image_landmarks[28],
            metric_type="knee_flexion"
        )

        # ----------------------------------------------------
        # HIPS
        # ----------------------------------------------------

        self._add_2d_specialized(
            joints["left_hip"],
            geometric_angle=calculate_2d_joint_angle(
                image_landmarks[11],
                image_landmarks[23],
                image_landmarks[25]
            ),
            metric_angle=calculate_2d_hip_flexion(
                image_landmarks[11],
                image_landmarks[23],
                image_landmarks[25]
            ),
            metric_type="hip_flexion"
        )

        self._add_2d_specialized(
            joints["right_hip"],
            geometric_angle=calculate_2d_joint_angle(
                image_landmarks[12],
                image_landmarks[24],
                image_landmarks[26]
            ),
            metric_angle=calculate_2d_hip_flexion(
                image_landmarks[12],
                image_landmarks[24],
                image_landmarks[26]
            ),
            metric_type="hip_flexion"
        )

        # ----------------------------------------------------
        # ELBOWS
        # ----------------------------------------------------

        self._add_2d_joint(
            joints["left_elbow"],
            image_landmarks[11],
            image_landmarks[13],
            image_landmarks[15],
            metric_type="elbow_flexion"
        )

        self._add_2d_joint(
            joints["right_elbow"],
            image_landmarks[12],
            image_landmarks[14],
            image_landmarks[16],
            metric_type="elbow_flexion"
        )

        # ----------------------------------------------------
        # SHOULDERS
        # ----------------------------------------------------

        self._add_2d_specialized(
            joints["left_shoulder"],
            geometric_angle=calculate_2d_joint_angle(
                image_landmarks[23],
                image_landmarks[11],
                image_landmarks[13]
            ),
            metric_angle=calculate_2d_shoulder_elevation(
                image_landmarks[23],
                image_landmarks[11],
                image_landmarks[13]
            ),
            metric_type="shoulder_elevation"
        )

        self._add_2d_specialized(
            joints["right_shoulder"],
            geometric_angle=calculate_2d_joint_angle(
                image_landmarks[24],
                image_landmarks[12],
                image_landmarks[14]
            ),
            metric_angle=calculate_2d_shoulder_elevation(
                image_landmarks[24],
                image_landmarks[12],
                image_landmarks[14]
            ),
            metric_type="shoulder_elevation"
        )

        # ----------------------------------------------------
        # ANKLES
        # ----------------------------------------------------

        self._add_2d_specialized(
            joints["left_ankle"],
            geometric_angle=calculate_2d_joint_angle(
                image_landmarks[25],
                image_landmarks[27],
                image_landmarks[31]
            ),
            metric_angle=calculate_2d_ankle_angle(
                image_landmarks[25],
                image_landmarks[27],
                image_landmarks[31]
            ),
            metric_type="ankle_geometric_angle"
        )

        self._add_2d_specialized(
            joints["right_ankle"],
            geometric_angle=calculate_2d_joint_angle(
                image_landmarks[26],
                image_landmarks[28],
                image_landmarks[32]
            ),
            metric_angle=calculate_2d_ankle_angle(
                image_landmarks[26],
                image_landmarks[28],
                image_landmarks[32]
            ),
            metric_type="ankle_geometric_angle"
        )

    # ========================================================
    # ADD GENERIC 2D JOINT
    # ========================================================

    def _add_2d_joint(
        self,
        joint,
        A,
        B,
        C,
        metric_type
    ):
        """
        Add 2D measurement for knee/elbow.

        These use:

            metric = 180 - geometric angle
        """

        geometric_angle = (
            calculate_2d_joint_angle(
                A,
                B,
                C
            )
        )

        if geometric_angle is None:

            joint["geometric_angle_2d"] = None
            joint["flexion_angle_2d"] = None
            joint["metric_angle_2d"] = None
            joint["metric_type_2d"] = metric_type
            joint["valid_2d"] = False

            return

        metric_angle = (
            180.0
            -
            geometric_angle
        )

        joint["geometric_angle_2d"] = float(
            geometric_angle
        )

        joint["flexion_angle_2d"] = float(
            metric_angle
        )

        joint["metric_angle_2d"] = float(
            metric_angle
        )

        joint["metric_type_2d"] = metric_type

        joint["valid_2d"] = True

    # ========================================================
    # ADD SPECIALIZED 2D JOINT
    # ========================================================

    def _add_2d_specialized(
        self,
        joint,
        geometric_angle,
        metric_angle,
        metric_type
    ):
        """
        Add a joint-specific 2D anatomical metric.

        Unlike the generic method, this does NOT
        automatically calculate:

            180 - geometric angle

        The specialized function has already
        determined the correct metric.
        """

        if (
            geometric_angle is None
            or metric_angle is None
        ):

            joint["geometric_angle_2d"] = None
            joint["flexion_angle_2d"] = None
            joint["metric_angle_2d"] = None
            joint["metric_type_2d"] = metric_type
            joint["valid_2d"] = False

            return

        joint["geometric_angle_2d"] = float(
            geometric_angle
        )

        joint["flexion_angle_2d"] = float(
            metric_angle
        )

        joint["metric_angle_2d"] = float(
            metric_angle
        )

        joint["metric_type_2d"] = metric_type

        joint["valid_2d"] = True

    # ========================================================
    # CREATE STANDARDIZED 3D RESULT
    # ========================================================

    def _create_joint_result(
        self,
        result,
        joint_type,
        metric_type
    ):
        """
        Create the standardized MMX result.

        Important:

            geometric_angle
                = raw geometric angle

            flexion_angle
                = anatomically interpreted metric

        For shoulders, flexion_angle contains
        shoulder elevation.

        For hips, flexion_angle contains
        hip flexion.

        For ankles, flexion_angle contains
        ankle geometric angle until neutral
        calibration is applied.
        """

        confidence = result["confidence"]
        valid = result["valid"]

        # ----------------------------------------------------
        # INVALID
        # ----------------------------------------------------

        if not valid:

            return {
                "geometric_angle": None,
                "flexion_angle": None,
                "metric_angle": None,
                "metric_type": metric_type,

                "confidence": float(
                    confidence
                ),

                "valid": False,
                "joint_type": joint_type,

                "geometric_angle_2d": None,
                "flexion_angle_2d": None,
                "metric_angle_2d": None,
                "metric_type_2d": metric_type,

                "valid_2d": False
            }

        # ----------------------------------------------------
        # RESULT ANGLE
        #
        # Specialized functions return their
        # anatomical metric directly.
        #
        # Knee/elbow still return geometric angle
        # from calculate_joint_angle_with_confidence,
        # so we convert those explicitly.
        # ----------------------------------------------------

        raw_angle = float(
            result["angle"]
        )

        if metric_type in (
            "knee_flexion",
            "elbow_flexion"
        ):

            geometric_angle = raw_angle

            metric_angle = (
                180.0
                -
                geometric_angle
            )

        else:

            # Hip, shoulder and ankle specialized
            # functions already return their metric.

            if metric_type == "hip_flexion":

                metric_angle = raw_angle

                # Reconstruct geometric angle
                # because hip flexion = 180 - geometric.

                geometric_angle = (
                    180.0
                    -
                    metric_angle
                )

            elif metric_type == "shoulder_elevation":

                metric_angle = raw_angle

                # Shoulder elevation is also:
                #
                # 180 - geometric angle

                geometric_angle = (
                    180.0
                    -
                    metric_angle
                )

            elif metric_type == "ankle_geometric_angle":

                geometric_angle = raw_angle

                metric_angle = raw_angle

            else:

                geometric_angle = raw_angle
                metric_angle = raw_angle

        return {

            "geometric_angle":
                float(
                    geometric_angle
                ),

            "flexion_angle":
                float(
                    metric_angle
                ),

            "metric_angle":
                float(
                    metric_angle
                ),

            "metric_type":
                metric_type,

            "confidence":
                float(
                    confidence
                ),

            "valid": True,

            "joint_type":
                joint_type,

            "geometric_angle_2d": None,

            "flexion_angle_2d": None,

            "metric_angle_2d": None,

            "metric_type_2d":
                metric_type,

            "valid_2d": False
        }





