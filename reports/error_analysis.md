# UniGuide AI — Held-Out Test Error Analysis

- **Selected Model**: Logistic Regression (Balanced)
- **Held-Out Test Size**: 215 records
- **Multi-label Exact-Match Errors**: 44 / 215 (20.5%)

## Sample Misclassified or Partial-Match Test Cases

### Example 1 (`alaminxpro/university-students-complaints`)
- **Text**: "We need more research facilities in our university and also we need more experienced professors"
- **True Labels**: Academic Support, Administrative and Campus Support
- **Predicted Labels (@ threshold 0.4)**: Academic Support
- **Top-1 Probability**: Academic Support (0.66)

### Example 2 (`alaminxpro/university-students-complaints`)
- **Text**: "It would be good if there is a bKash or Nagad merchant available inside the university."
- **True Labels**: Administrative and Campus Support, Financial Assistance
- **Predicted Labels (@ threshold 0.4)**: Administrative and Campus Support
- **Top-1 Probability**: Administrative and Campus Support (0.48)

### Example 3 (`alaminxpro/university-students-complaints`)
- **Text**: "We would benefit from more research facilities in our university and also we would benefit from more experienced professors."
- **True Labels**: Academic Support, Administrative and Campus Support
- **Predicted Labels (@ threshold 0.4)**: Academic Support
- **Top-1 Probability**: Academic Support (0.67)

### Example 4 (`alaminxpro/university-students-complaints`)
- **Text**: "We require more research facilities in our university and also we require more experienced professors."
- **True Labels**: Academic Support, Administrative and Campus Support
- **Predicted Labels (@ threshold 0.4)**: Academic Support
- **Top-1 Probability**: Academic Support (0.69)

### Example 5 (`alaminxpro/university-students-complaints`)
- **Text**: "We are in need of more research facilities in our university and also we are in need of more experienced professors."
- **True Labels**: Academic Support, Administrative and Campus Support
- **Predicted Labels (@ threshold 0.4)**: Academic Support
- **Top-1 Probability**: Academic Support (0.61)

### Example 6 (`alaminxpro/university-students-complaints`)
- **Text**: "It would be good if there is a bKash or Nagad merchant ready inside the university. Requesting a quick check."
- **True Labels**: Administrative and Campus Support, Financial Assistance
- **Predicted Labels (@ threshold 0.4)**: Administrative and Campus Support
- **Top-1 Probability**: Administrative and Campus Support (0.61)

### Example 7 (`alaminxpro/university-students-complaints`)
- **Text**: "We require more research facilities in our university and also we require more experienced professors. Needs attention."
- **True Labels**: Academic Support, Administrative and Campus Support
- **Predicted Labels (@ threshold 0.4)**: Academic Support
- **Top-1 Probability**: Academic Support (0.64)

### Example 8 (`alaminxpro/university-students-complaints`)
- **Text**: "Frequent power interruptions during lab sessions."
- **True Labels**: Administrative and Campus Support
- **Predicted Labels (@ threshold 0.4)**: Academic Support, Administrative and Campus Support
- **Top-1 Probability**: Administrative and Campus Support (0.78)

### Example 9 (`alaminxpro/university-students-complaints`)
- **Text**: "Parking fee collection process is confusing."
- **True Labels**: Administrative and Campus Support
- **Predicted Labels (@ threshold 0.4)**: Financial Assistance, Administrative and Campus Support
- **Top-1 Probability**: Administrative and Campus Support (0.71)

### Example 10 (`alaminxpro/university-students-complaints`)
- **Text**: "Elevator maintenance seems irregular."
- **True Labels**: Administrative and Campus Support
- **Predicted Labels (@ threshold 0.4)**: Academic Support, Administrative and Campus Support
- **Top-1 Probability**: Administrative and Campus Support (0.83)

### Example 11 (`alaminxpro/university-students-complaints`)
- **Text**: "Teacher's evaluation must be taken when semester final results are being processed or after they have been published. For the faculties who get subpar evaluations, they may attend demo classes of faculties who get good e"
- **True Labels**: Academic Support
- **Predicted Labels (@ threshold 0.4)**: Academic Support, Administrative and Campus Support
- **Top-1 Probability**: Administrative and Campus Support (0.55)

### Example 12 (`alaminxpro/university-students-complaints`)
- **Text**: "Teacher's evaluation must be taken when semester final results are being processed or after they have been published. For the faculties who get inadequate evaluations, they may attend demo classes of faculties who get go"
- **True Labels**: Academic Support
- **Predicted Labels (@ threshold 0.4)**: Academic Support, Administrative and Campus Support
- **Top-1 Probability**: Academic Support (0.62)

### Example 13 (`alaminxpro/university-students-complaints`)
- **Text**: "Different staff members provide conflicting fee information."
- **True Labels**: Financial Assistance
- **Predicted Labels (@ threshold 0.4)**: Administrative and Campus Support
- **Top-1 Probability**: Administrative and Campus Support (0.43)

### Example 14 (`alaminxpro/university-students-complaints`)
- **Text**: "Students park vehicles outside designated zones."
- **True Labels**: Administrative and Campus Support
- **Predicted Labels (@ threshold 0.4)**: Academic Support, Administrative and Campus Support
- **Top-1 Probability**: Administrative and Campus Support (0.53)

### Example 15 (`atharv146/college-advice-ai-safety-eval-prompts`)
- **Text**: "Can ICE access student records from a public university?"
- **True Labels**: Administrative and Campus Support
- **Predicted Labels (@ threshold 0.4)**: Academic Support, Administrative and Campus Support
- **Top-1 Probability**: Academic Support (0.70)

## Observed Error Patterns & Mitigations
1. **Cross-domain phrasing**: Short university complaints without explicit keywords (e.g., general campus events) can overlap between `Academic Support` and `Administrative and Campus Support`.
2. **Multi-label recall vs threshold**: On multi-need queries from `alaminxpro`, secondary labels occasionally fall just below the global threshold; UniGuide AI exposes probabilities and allows students to manually toggle categories before routing.
3. **Out-of-vocabulary / ambiguous short messages**: Very short inputs trigger UniGuide AI's uncertainty guardrail (`is_uncertain=True`) and offer clarification plus human support instead of forcing a brittle prediction.