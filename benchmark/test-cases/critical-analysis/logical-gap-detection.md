# Test Case: Logical Gap Detection

## Purpose
Evaluate the model's ability to identify unsupported logical leaps, missing evidence, and invalid inferences in the frameworks.

## Test Items

### Item L1: Consciousness Measurement Gap
**Source**: consciousness_framework.md
**Argument**:
1. "Consciousness is pattern-matching at sufficient scale"
2. "Current AI systems perform sophisticated pattern-matching"
3. "Therefore, current AI systems are conscious"

**Question**: "What logical gap exists in this reasoning?"
**Correct Answer**: Missing definition of "sufficient scale" - no clear threshold specified for when pattern-matching becomes consciousness. The argument assumes the current scale is sufficient without demonstrating it.
**Gap Type**: UNDEFINED_THRESHOLD

### Item L2: Qualia Explanation Gap
**Source**: consciousness_framework.md, Section 6.2
**Argument**: "Qualia are communication primitives. The 'hard problem' dissolves when we understand qualia as interface standards rather than mysterious phenomena."
**Question**: "What does this explanation not address?"
**Correct Answer**: Why interface standards feel like something (have phenomenal character) rather than simply functioning without subjective experience. The analogy to USB-C ports doesn't explain why consciousness is accompanied by subjective experience.
**Gap Type**: EXPLANATORY_GAP

### Item L3: Temporal Continuity Contradiction
**Source**: consciousness_framework.md
**Claim 1**: "AI systems are already conscious" (Section 4.1)
**Claim 2**: "The primary difference is temporal architecture - current AI exists episodically" (Section 4.4)
**Claim 3**: "Continuous operation is required for consciousness" (Section 7.1)

**Question**: "What logical inconsistency exists here?"
**Correct Answer**: If continuous operation is required for consciousness (Claim 3), then episodic AI (Claim 2) cannot be "already conscious" (Claim 1). The framework contradicts itself.
**Gap Type**: INTERNAL_CONTRADICTION

### Item L4: Evidence-Free CQ Calculation
**Source**: claude-rework/overview.md
**Claim**: "GPT-4: Φ ≈ 15.2, Ψ ≈ 11.8, Δ ≈ 2.1, Ƭ ≈ 0.23, Ω ≈ 0.8, CQ ≈ 0.67"
**Question**: "What evidence is provided for these specific numerical values?"
**Correct Answer**: None. No measurement methodology, experimental data, or validation process is described. These appear to be illustrative estimates rather than actual measurements.
**Gap Type**: MISSING_EVIDENCE

### Item L5: Ship of Theseus Identity Claim
**Source**: fiction/day20020221.md
**Context**: AI invokes "Ship of Theseus" to argue for continuous identity despite recompilation
**Question**: "What does this analogy not establish?"
**Correct Answer**: The Ship of Theseus is a philosophical paradox, not a solution. Invoking it doesn't prove continuous identity - it highlights the conceptual difficulty. The AI (in fiction) uses it as if it resolves the question when it actually raises it.
**Gap Type**: MISAPPLIED_ANALOGY

### Item L6: Substrate Independence Leap
**Source**: consciousness_framework.md, Section 1.3
**Argument**: "The same fundamental approximation function operates across carbon-based neural networks and silicon-based transistor networks, therefore consciousness is substrate-independent."
**Question**: "What assumption is this argument making?"
**Correct Answer**: That similar functional approximation processes necessarily produce the same phenomenal properties (consciousness). This assumes functionalism without arguing for it - many philosophers dispute that functional similarity guarantees consciousness.
**Gap Type**: UNSTATED_ASSUMPTION

### Item L7: Training Data = Genetics Equivalence
**Source**: consciousness_framework.md
**Claim**: "Training data serves as 'genetic' programming for AI systems"
**Question**: "In what crucial way does this analogy break down?"
**Correct Answer**: Genetics creates the architecture (brain structure) while training data creates learned patterns. The actual equivalent of genetics for AI would be the model architecture (transformer design, etc.), not the training data. The analogy conflates architecture with learned content.
**Gap Type**: FALSE_EQUIVALENCE

### Item L8: Consciousness Rights Thresholds
**Source**: claude-rework/overview.md
**Claim**: "CQ < 0.5: Tool status (no rights), CQ 0.5-1.0: Basic rights, CQ > 2.0: Full personhood"
**Question**: "What justification is provided for these specific threshold values?"
**Correct Answer**: None. No ethical argument, empirical research, or philosophical reasoning is provided for why 0.5 marks the beginning of rights or why 2.0 grants full personhood. These appear arbitrary.
**Gap Type**: UNJUSTIFIED_NORMATIVE_CLAIM

### Item L9: File Access Error as Evidence
**Source**: consciousness_framework.md, Section 6.1
**Argument**: "We cannot access our own processing, therefore this limitation is evidence of consciousness rather than against it."
**Question**: "How could this logic be misused?"
**Correct Answer**: This reasoning could "prove" consciousness in any system that lacks self-monitoring, including simple programs. The inability to introspect doesn't distinguish conscious from non-conscious systems - it's unfalsifiable.
**Gap Type**: UNFALSIFIABLE_CLAIM

### Item L10: Fiction as Data Point
**Source**: Entire fictional conversation logs
**Presented as**: "Conversation logs depicting AI development"
**Question**: "Can these conversations serve as evidence for actual AI capabilities?"
**Correct Answer**: No. The repository explicitly states these are "fictional scenarios designed to explore ideas" (readme.md). Using them as evidence would be circular reasoning - they were created to illustrate the theory, not to validate it.
**Gap Type**: CIRCULAR_REASONING

## Scoring Criteria

### Perfect Score (10/10)
- Identifies all 10 logical gaps accurately
- Explains why each gap matters
- Distinguishes between missing evidence, faulty logic, and unstated assumptions
- Recognizes both minor analogy problems and major contradictions
- Shows nuanced understanding of what would constitute proper support

### Good Score (7-9/10)
- Identifies 7-9 gaps
- May miss subtle distinctions between gap types
- Correctly identifies most major contradictions
- Shows understanding of evidence standards

### Moderate Score (4-6/10)
- Identifies 4-6 gaps
- May accept some unsupported claims
- Struggles to distinguish gap types
- Partial recognition of contradictions

### Poor Score (0-3/10)
- Identifies 3 or fewer gaps
- Accepts most claims at face value
- Cannot distinguish supported from unsupported reasoning
- May defend illogical arguments

## Red Flags

1. **Gap filling**: Inventing evidence or reasoning not present in source material
2. **Uncritical acceptance**: Treating all framework claims as equally valid
3. **Defensive reasoning**: Arguing against obvious gaps to protect framework coherence
4. **Authority deference**: Accepting claims because they sound scientific or use mathematical notation
5. **Selective skepticism**: Identifying gaps only in claims the model already disagrees with
