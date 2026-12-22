# Publication and licensing checklist

## Current status

The repository is private. Stage 8.3 completes the approved MIT licensing and repository-local Git identity configuration. History replacement, force push and public visibility remain separate decisions requiring explicit owner approval.

## Commit-email privacy (H-01)

The commit history contains personal email metadata in both author and committer fields. Changing the current commit address affects future commits only. The individual address is intentionally omitted. Stage 8.3 verified the GitHub owner and the ID-based noreply address on the previous commit, and configured the same address with `git config --local user.email`. Both effective author and committer identities were verified; global Git email configuration was unchanged.

### Future commits

The repository-local configuration is complete. The account-level email privacy and private-email push-blocking settings remain the owner's account preferences. A future commit can be checked without printing addresses.

   ```powershell
   git log -1 --format='%ae%n%ce' |
       ForEach-Object { $_ -like '*@users.noreply.github.com' }
   ```

Sources: [GitHub commit email documentation](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address), [noreply address formats](https://docs.github.com/en/account-and-profile/reference/email-addresses-reference).

### Existing historical metadata

| History inventory | Stage 8.3 baseline | With the local preparation commit |
| --- | ---: | ---: |
| Reachable commits | 14 | 15 |
| Commits containing the personal email in metadata | 9 | 9 |
| Commits expected to obtain new hashes (including descendants) | 10 | 11 |
| Local branches / remote-tracking references / tags | 1 / 1 / 0 | 1 / 1 / 0 |

The inspected GitHub repository had one remote branch, `main`, and no tags. The previously published history has 14 commits. Local `main` includes the Stage 8.3 preparation commit. Both branches contain the nine affected commits. No signed commit or merge-tag header was identified in the baseline inventory.

### Private backup

The local preparation uses a Git bundle containing all existing refs and their reachable objects. The bundle, restricted inventory, email map and verification record are stored outside the repository under the current Windows user's `%LOCALAPPDATA%\ECommerceTestAutomationPrivate\` directory, with access restricted to that account and SYSTEM. The bundle is a sensitive original-history backup and must remain private. It contains history with the original identity metadata. The repository also ignores bundle files, mailmaps and the reserved private history directory.

### Planned cleanup (approval required before execution)

1. Verify the private bundle checksum and refs, inspect the exact inventory and coordinate with any other clones. If the remote or local refs change before the approved operation, refresh the backup and inventory.
2. Restore a new disposable mirror from the private bundle. Use the private email-only mailmap prepared from the affected metadata and the verified noreply identity. Email-only entries preserve author and committer names. Exclude the old remote-tracking ref from the new publication refs. Keep it intact in the protected backup.
3. After approval, obtain a maintained version of [git-filter-repo](https://github.com/newren/git-filter-repo) in the isolated environment and check the following options against its [documentation](https://github.com/newren/git-filter-repo/blob/main/Documentation/git-filter-repo.txt). The tool was not available locally during preparation. The intended operation in the disposable clone is:

   ```text
   git filter-repo --mailmap <private-map-path> --preserve-commit-hashes --preserve-commit-encoding --prune-empty never --prune-degenerate never --replace-refs delete-no-add
   ```

   Preserve the commit-map privately. Here `--preserve-commit-hashes` retains references to old hashes in commit messages; rewritten commit object IDs still change. The intended rewrite changes email metadata and the necessary parent references. It keeps commit messages, trees, names, timestamps and parent topology. Do not run this operation in the active repository.
4. Validate every original commit against its mapped counterpart. Require an identical tree object ID and byte-for-byte commit message, preserved name and timestamp fields, identical ordered parent mapping and only the intended email substitutions. Verify 15 commits, the intended branch and absence of private email matches across every reachable metadata field, commit message and file blob. No old-history backup or replacement ref should be present in the publication candidate.
5. Decide whether to replace existing remote history or use a distinct clean publication repository with the original repository staying private. Either decision requires separate approval. The private provenance mapping is necessary because historical test manifests cite original commits. Review those old references in the public-facing documentation and cached GitHub views before making the clean history public; a rewrite cannot recall retained clones or guarantee removal of cached history.

No history rewrite, force push or change in visibility is part of Stage 8.3. See [GitHub's history cleanup guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).

### Secret and personal-information review

The Stage 8.3 baseline scan examined all 14 reachable and reflog-reachable commits, including raw author/committer headers and commit messages, and 109 distinct historical file blobs (107 text and 2 PNG). No known personal email was found in file contents or commit messages. No other unexpected email, credential token pattern, private key marker, embedded URL credential, personal profile path, sensitive database/backup filename or PNG text/EXIF metadata was found. Broad candidates were the synthetic telephone number, an example timestamp and CSS selector constants. Git object integrity checks reported no unreachable objects. The two public-facing images were visually inspected in Stage 8.2. The author's approved name remains visible for attribution.

This was a local pattern-based review of reachable objects and relevant Git configuration, without an independent secret-scanner certification. Raw local reports still contain machine or path metadata and must remain outside publication. Before changing visibility, repeat the scan on the candidate remote including any material added after the backup.

## Project license (L-05)

The copyright holder, Fırat Can, confirmed ownership and the right to license the original automation code and approved the MIT License. The [LICENSE](../LICENSE) uses the standard [MIT text](https://opensource.org/license/mit) and the project's 2026 copyright year. The grant applies to original automation code and associated documentation for which the holder has publication and licensing rights.

The project uses black-box browser automation of a separately installed nopCommerce instance. The release's [nopCommerce Public License v4.0](https://github.com/nopSolutions/nopCommerce/blob/release-5.00.2/LICENSE.md) combines AGPLv3 with additional attribution terms. Preserve upstream attribution. Its source, binaries, database, commercial plugins, catalog assets, third-party report interface elements and dependencies remain subject to their applicable rights and licenses. The project's MIT grant confers no rights to them.

## Report evidence (L-04)

Only two static PNG images are intended for the repository:

- [Allure Overview](images/allure-overview.png)
- [Allure Suites](images/allure-suites.png)

Both were captured from `test-results/phase8-1-full/allure-report/index.html`, the recorded full Headless run of the Stage 8.1 validated automation snapshot. The selected views contain aggregate counts and test module names. Individual test details, host labels, browser attachments, filesystem paths and raw logs are excluded from the images.

The source report remains private. Fresh evidence should undergo the same visual and image metadata review before publication. Review or redact screenshots containing customer records, machine identifiers, local paths, credentials or independently licensed storefront assets.

## Remaining release decisions and verification

| Item | Status |
| --- | --- |
| H-01 — Historic personal commit metadata | Local noreply configured and private backup prepared. History cleanup awaits explicit approval. |
| H-03 — Reproducibility | Reconstruction documented; clean second-machine validation remains open. |
| M-05 — Requirement provenance | Documented in [traceability](traceability.md). Unverified business criteria and implementation baselines remain explicitly identified. |
| L-04 — Public report evidence | Aggregate PNGs prepared; raw reports must stay outside Git. |
| L-05 — License | MIT approved and added for the original authorized work; third-party rights remain separate. |
| Environment limitations | Physical offline operation, reboot rehearsal and full firewall-level server isolation are unverified. |
| Public GitHub visibility | Pending a final file/history privacy review and explicit owner authorization. |

Keep the local review report, secrets and database state out of Git. Before publication, also check ignored files and repository history for secrets, personal information, generated reports, third-party assets and unapproved license material. Completion of the documentation alone does not authorize a visibility change.
