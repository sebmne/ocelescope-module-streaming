//! Compares two object-centric process trees by their footprints (van Detten et al., BPM 2026),
//! with the implementation in rust4pm.
//!
//! Usage: footprint REFERENCE.json MODEL.json
//!
//! Prints the fitness and precision of the model with respect to the reference as JSON, for control
//! flow and multiplicity. The identity score is left out: it is 1 for all trees without identity
//! nodes. Invalid trees are rejected, since rust4pm gives them an empty footprint, with which
//! missing patterns would count as perfect scores.

use std::process::ExitCode;

use process_mining::conformance::object_centric::footprint_based_ocpt::compute_footprint_conformance_ocpt_vs_ocpt;
use process_mining::core::process_models::object_centric::ocpt::OCPT;
use serde_json::json;

fn load(path: &str) -> Result<OCPT, String> {
    let text = std::fs::read_to_string(path).map_err(|error| format!("{path}: {error}"))?;
    let tree: OCPT = serde_json::from_str(&text).map_err(|error| format!("{path}: {error}"))?;
    if tree.is_valid() {
        Ok(tree)
    } else {
        Err(format!("{path}: the tree is not valid"))
    }
}

fn compare(reference: &str, model: &str) -> Result<String, String> {
    let scores = compute_footprint_conformance_ocpt_vs_ocpt(&load(reference)?, &load(model)?);
    let result = json!({
        "control_flow": { "fitness": scores.control_fitness, "precision": scores.control_precision },
        "multiplicity": { "fitness": scores.multiplicity_fitness, "precision": scores.multiplicity_precision },
    });
    Ok(result.to_string())
}

fn main() -> ExitCode {
    let arguments: Vec<String> = std::env::args().skip(1).collect();
    let result = match arguments.as_slice() {
        [reference, model] => compare(reference, model),
        _ => Err("usage: footprint REFERENCE.json MODEL.json".to_string()),
    };
    match result {
        Ok(scores) => {
            println!("{scores}");
            ExitCode::SUCCESS
        }
        Err(message) => {
            eprintln!("{message}");
            ExitCode::FAILURE
        }
    }
}
