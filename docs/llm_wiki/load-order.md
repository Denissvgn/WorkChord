# Load order

Topological module load / startup order and import-time side effects.

## Load order

<!-- Dependency-first order: each module loads after the internal modules it imports. -->

TypeScript binding imports are possible startup constraints: their emission depends on compiler settings. Guaranteed-erased type imports are excluded. This is a static projection, not an emitted-JavaScript execution trace.

1. [admin_read](modules/admin_read.md)
2. [agent_contract](modules/agent_contract.md)
3. [agent_key_file](modules/agent_key_file.md)
4. [autonomy_canonical](modules/autonomy_canonical.md)
5. [autonomy___init__](modules/autonomy___init__.md)
6. [loader](modules/loader.md)
7. [postgresql___init__](modules/postgresql___init__.md)
8. [topology](modules/topology.md)
9. [execution_mode](modules/execution_mode.md)
10. [signing](modules/signing.md)
11. [charter](modules/charter.md)
12. [contracts___init__](modules/contracts___init__.md)
13. [evidence](modules/evidence.md)
14. [leases](modules/leases.md)
15. [orchestration](modules/orchestration.md)
16. [preflight](modules/preflight.md)
17. [providers](modules/providers.md)
18. [status](modules/status.md)
19. [handoff](modules/handoff.md)
20. [build_identity](modules/build_identity.md)
21. [autonomy_server_acceptance](modules/autonomy_server_acceptance.md)
22. [acceptance_artifacts](modules/acceptance_artifacts.md)
23. [ci_scope](modules/ci_scope.md)
24. [agent_preflight](modules/agent_preflight.md)
25. [iteration_ci_jobs](modules/iteration_ci_jobs.md)
26. [iteration_ci](modules/iteration_ci.md)
27. [iteration_hook_process](modules/iteration_hook_process.md)
28. [iteration_profiles](modules/iteration_profiles.md)
29. [iteration_hooks](modules/iteration_hooks.md)
30. [iteration_watch](modules/iteration_watch.md)
31. [cli_server_acceptance](modules/cli_server_acceptance.md)
32. [validate_dex_registration](modules/validate_dex_registration.md)
33. [database_config](modules/database_config.md)
34. [database_migration_manifest](modules/database_migration_manifest.md)
35. [database_migration_cutover](modules/database_migration_cutover.md)
36. [cli_cutover](modules/cli_cutover.md)
37. [database_migration_closeout](modules/database_migration_closeout.md)
38. [cli_closeout](modules/cli_closeout.md)
39. [project_identity](modules/project_identity.md)
40. [allocation_identity](modules/allocation_identity.md)
41. [demo_mode](modules/demo_mode.md)
42. [config](modules/config.md)
43. [app_authority](modules/app_authority.md)
44. [local_admin_code](modules/local_admin_code.md)
45. [team_links](modules/team_links.md)
46. [20260928_0001_initial_schema](modules/20260928_0001_initial_schema.md)
47. [20260930_0002_profile_capacity](modules/20260930_0002_profile_capacity.md)
48. [20260930_0003_delivery_dependencies](modules/20260930_0003_delivery_dependencies.md)
49. [20260930_0004_discussion](modules/20260930_0004_discussion.md)
50. [20261003_0005_native_connections](modules/20261003_0005_native_connections.md)
51. [20261004_0006_delivery_observations](modules/20261004_0006_delivery_observations.md)
52. [20261004_0007_execution_usage](modules/20261004_0007_execution_usage.md)
53. [20261007_0008_time_entries](modules/20261007_0008_time_entries.md)
54. [20261008_0009_project_identity](modules/20261008_0009_project_identity.md)
55. [20261009_0010_allocation_identity](modules/20261009_0010_allocation_identity.md)
56. [20261009_0011_profile_identity](modules/20261009_0011_profile_identity.md)
57. [20261111_0012_session_work_profile](modules/20261111_0012_session_work_profile.md)
58. [20261111_0013_local_comment_authors](modules/20261111_0013_local_comment_authors.md)
59. [20261115_0014_observer_sessions](modules/20261115_0014_observer_sessions.md)
60. [20261116_0015_agdash_link_provider](modules/20261116_0015_agdash_link_provider.md)
61. [20261116_0016_runtime_observations](modules/20261116_0016_runtime_observations.md)
62. [20261116_0017_run_harness_session](modules/20261116_0017_run_harness_session.md)
63. [20261120_0018_review_provenance](modules/20261120_0018_review_provenance.md)
64. [20261121_0019_execution_planning_window](modules/20261121_0019_execution_planning_window.md)
65. [20261121_0020_annual_calendar_coverage](modules/20261121_0020_annual_calendar_coverage.md)
66. [20261124_0021_maintenance_windows](modules/20261124_0021_maintenance_windows.md)
67. [20261124_0022_capacity_adjustments](modules/20261124_0022_capacity_adjustments.md)
68. [20261124_0023_task_replacements](modules/20261124_0023_task_replacements.md)
69. [20261124_0024_delivery_dependency_target_branch](modules/20261124_0024_delivery_dependency_target_branch.md)
70. [20261126_0025_catalog_local_first](modules/20261126_0025_catalog_local_first.md)
71. [20261126_0026_review_record_kind](modules/20261126_0026_review_record_kind.md)
72. [20261126_0027_task_postponements](modules/20261126_0027_task_postponements.md)
73. [20261126_0028_team_runtime_identity](modules/20261126_0028_team_runtime_identity.md)
74. [20261126_0029_catalog_effort](modules/20261126_0029_catalog_effort.md)
75. [20261127_0030_task_supersession](modules/20261127_0030_task_supersession.md)
76. [20261127_0031_routing_qualification_keys](modules/20261127_0031_routing_qualification_keys.md)
77. [20261127_0032_routing_calibration_contracts](modules/20261127_0032_routing_calibration_contracts.md)
78. [20261127_0033_project_routing_conflict_mode](modules/20261127_0033_project_routing_conflict_mode.md)
79. [20261128_0035_github_merge_rule_scope](modules/20261128_0035_github_merge_rule_scope.md)
80. [20261128_0036_reviewed_task_version](modules/20261128_0036_reviewed_task_version.md)
81. [20261202_0036_iteration_closure](modules/20261202_0036_iteration_closure.md)
82. [20261202_0040_release_move_archive](modules/20261202_0040_release_move_archive.md)
83. [20261202_0041_release_deployments](modules/20261202_0041_release_deployments.md)
84. [20261202_0042_assignment_harness_sessions](modules/20261202_0042_assignment_harness_sessions.md)
85. [20261202_0043_run_harness_sessions](modules/20261202_0043_run_harness_sessions.md)
86. [20261202_0045_project_github_repositories](modules/20261202_0045_project_github_repositories.md)
87. [20261202_0046_task_merge_approvals](modules/20261202_0046_task_merge_approvals.md)
88. [20261202_0047_iteration_merge_policy](modules/20261202_0047_iteration_merge_policy.md)
89. [20261206_0048_model_cards](modules/20261206_0048_model_cards.md)
90. [20261206_0049_workspace_admin_grants](modules/20261206_0049_workspace_admin_grants.md)
91. [20261206_0050_admin_step_up](modules/20261206_0050_admin_step_up.md)
92. [20261206_0051_admin_key_usage](modules/20261206_0051_admin_key_usage.md)
93. [20261206_0052_supplier_accounts](modules/20261206_0052_supplier_accounts.md)
94. [20261206_0053_supplier_run_charges](modules/20261206_0053_supplier_run_charges.md)
95. [20261206_0054_supplier_model_settings](modules/20261206_0054_supplier_model_settings.md)
96. [20261206_0055_supplier_cost_limits](modules/20261206_0055_supplier_cost_limits.md)
97. [20261206_0056_iteration_model_targets](modules/20261206_0056_iteration_model_targets.md)
98. [20261208_0057_confirmed_privileged_scopes](modules/20261208_0057_confirmed_privileged_scopes.md)
99. [20261208_0058_profile_merge_tombstones](modules/20261208_0058_profile_merge_tombstones.md)
100. [20261209_0059_person_merge_approvals](modules/20261209_0059_person_merge_approvals.md)
101. [20261209_0060_task_approvals](modules/20261209_0060_task_approvals.md)
102. [20261210_0061_model_card_price_end](modules/20261210_0061_model_card_price_end.md)
103. [20261210_0062_model_catalog_archive](modules/20261210_0062_model_catalog_archive.md)
104. [20261210_0063_model_binding_archive](modules/20261210_0063_model_binding_archive.md)
105. [20261210_0064_agent_directory_archive](modules/20261210_0064_agent_directory_archive.md)
106. [20261211_0065_supplier_account_assignment](modules/20261211_0065_supplier_account_assignment.md)
107. [20261211_0066_pm_harnesses_and_project_owners](modules/20261211_0066_pm_harnesses_and_project_owners.md)
108. [20261211_0067_agent_team_display_names](modules/20261211_0067_agent_team_display_names.md)
109. [20261212_0068_operating_teams](modules/20261212_0068_operating_teams.md)
110. [20261212_0069_quota_coverage](modules/20261212_0069_quota_coverage.md)
111. [20261212_0070_task_model_choice](modules/20261212_0070_task_model_choice.md)
112. [query_limits](modules/query_limits.md)
113. [refusal_next_steps](modules/refusal_next_steps.md)
114. [app_project_access](modules/app_project_access.md)
115. [runtime_telemetry](modules/runtime_telemetry.md)
116. [database_runtime](modules/database_runtime.md)
117. [app_maintenance](modules/app_maintenance.md)
118. [mutation_versions](modules/mutation_versions.md)
119. [schemas_agent_planning](modules/schemas_agent_planning.md)
120. [agent_skill_bundle](modules/agent_skill_bundle.md)
121. [schemas_autonomy](modules/schemas_autonomy.md)
122. [schemas_common](modules/schemas_common.md)
123. [schemas_delivery_dependency](modules/schemas_delivery_dependency.md)
124. [delivery_metrics](modules/delivery_metrics.md)
125. [schemas_execution_usage](modules/schemas_execution_usage.md)
126. [import_review](modules/import_review.md)
127. [schemas_intake](modules/schemas_intake.md)
128. [schemas_label](modules/schemas_label.md)
129. [schemas_maintenance](modules/schemas_maintenance.md)
130. [manual_provenance](modules/manual_provenance.md)
131. [merge_approval](modules/merge_approval.md)
132. [schemas_network_access](modules/schemas_network_access.md)
133. [schemas_agent_connect](modules/schemas_agent_connect.md)
134. [schemas_operating_teams](modules/schemas_operating_teams.md)
135. [schemas_plan_share](modules/schemas_plan_share.md)
136. [planning_inputs](modules/planning_inputs.md)
137. [schemas_calendar](modules/schemas_calendar.md)
138. [schemas_pm](modules/schemas_pm.md)
139. [schemas_review_evidence](modules/schemas_review_evidence.md)
140. [schemas_saved_view](modules/schemas_saved_view.md)
141. [schemas_scheduling_rules](modules/schemas_scheduling_rules.md)
142. [schemas_session](modules/schemas_session.md)
143. [snapshot](modules/snapshot.md)
144. [schemas_system_settings](modules/schemas_system_settings.md)
145. [schemas_email_settings](modules/schemas_email_settings.md)
146. [schemas_task_approval](modules/schemas_task_approval.md)
147. [schemas_task_domain](modules/schemas_task_domain.md)
148. [schemas_project_access](modules/schemas_project_access.md)
149. [agent_team_setup](modules/agent_team_setup.md)
150. [schemas_supplier_quota](modules/schemas_supplier_quota.md)
151. [schemas_task_model_choice](modules/schemas_task_model_choice.md)
152. [schemas_task_replacement](modules/schemas_task_replacement.md)
153. [task_routing](modules/task_routing.md)
154. [schemas_task_brief](modules/schemas_task_brief.md)
155. [schemas_llm](modules/schemas_llm.md)
156. [schemas_team](modules/schemas_team.md)
157. [schemas_template](modules/schemas_template.md)
158. [schemas_time_entry](modules/schemas_time_entry.md)
159. [time_report](modules/time_report.md)
160. [schemas_work_metrics](modules/schemas_work_metrics.md)
161. [schemas_iteration](modules/schemas_iteration.md)
162. [schemas_project](modules/schemas_project.md)
163. [schemas_release](modules/schemas_release.md)
164. [security](modules/security.md)
165. [server_features](modules/server_features.md)
166. [agent_routing_policy](modules/agent_routing_policy.md)
167. [agent_routing](modules/agent_routing.md)
168. [schemas_model_card](modules/schemas_model_card.md)
169. [schemas_routing_calibration](modules/schemas_routing_calibration.md)
170. [schemas_routing_qualification](modules/schemas_routing_qualification.md)
171. [agent_routing_rollout](modules/agent_routing_rollout.md)
172. [agent_skill_bundle_service](modules/agent_skill_bundle_service.md)
173. [agent_team_credentials](modules/agent_team_credentials.md)
174. [bounded_scope_reads](modules/bounded_scope_reads.md)
175. [language_service](modules/language_service.md)
176. [model_identity](modules/model_identity.md)
177. [services_network_access](modules/services_network_access.md)
178. [routers_agent_connect](modules/routers_agent_connect.md)
179. [plan_checkpoints](modules/plan_checkpoints.md)
180. [planning_issues](modules/planning_issues.md)
181. [upgrade_service](modules/upgrade_service.md)
182. [upgrade](modules/upgrade.md)
183. [settings_read](modules/settings_read.md)
184. [sql_semantics](modules/sql_semantics.md)
185. [command_reason](modules/command_reason.md)
186. [exceptions](modules/exceptions.md)
187. [github_links](modules/github_links.md)
188. [schemas_github](modules/schemas_github.md)
189. [not_found](modules/not_found.md)
190. [commands](modules/commands.md)
191. [import_review_service](modules/import_review_service.md)
192. [planning_input_context](modules/planning_input_context.md)
193. [public_origin](modules/public_origin.md)
194. [text_similarity](modules/text_similarity.md)
195. [time](modules/time.md)
196. [observability](modules/observability.md)
197. [app_database](modules/app_database.md)
198. [models_autonomy](modules/models_autonomy.md)
199. [models_calendar](modules/models_calendar.md)
200. [models_capacity](modules/models_capacity.md)
201. [models_database_migration](modules/models_database_migration.md)
202. [models_delivery_dependency](modules/models_delivery_dependency.md)
203. [models_discussion](modules/models_discussion.md)
204. [models_execution_usage](modules/models_execution_usage.md)
205. [models_external_link](modules/models_external_link.md)
206. [models_github](modules/models_github.md)
207. [models_identity](modules/models_identity.md)
208. [models_iteration](modules/models_iteration.md)
209. [models_label](modules/models_label.md)
210. [models_maintenance](modules/models_maintenance.md)
211. [native_connection](modules/native_connection.md)
212. [models_operating_teams](modules/models_operating_teams.md)
213. [models_outbound_webhook](modules/models_outbound_webhook.md)
214. [models_plan_share](modules/models_plan_share.md)
215. [models_pm](modules/models_pm.md)
216. [models_release](modules/models_release.md)
217. [models_project](modules/models_project.md)
218. [models_request_source](modules/models_request_source.md)
219. [models_routing_calibration](modules/models_routing_calibration.md)
220. [models_routing_qualification](modules/models_routing_qualification.md)
221. [models_runtime_observation](modules/models_runtime_observation.md)
222. [models_saved_view](modules/models_saved_view.md)
223. [models_supplier_quota](modules/models_supplier_quota.md)
224. [models_system_settings](modules/models_system_settings.md)
225. [models_task](modules/models_task.md)
226. [recovery](modules/recovery.md)
227. [models_task_approval](modules/models_task_approval.md)
228. [models_task_brief](modules/models_task_brief.md)
229. [task_merge_approval](modules/task_merge_approval.md)
230. [models_task_postponement](modules/models_task_postponement.md)
231. [models_task_replacement](modules/models_task_replacement.md)
232. [task_status_log](modules/task_status_log.md)
233. [team_member](modules/team_member.md)
234. [models_agent](modules/models_agent.md)
235. [delivery_observation](modules/delivery_observation.md)
236. [models_model_card](modules/models_model_card.md)
237. [task_acceptance](modules/task_acceptance.md)
238. [models_template](modules/models_template.md)
239. [models_time_entry](modules/models_time_entry.md)
240. [models_triage](modules/models_triage.md)
241. [user_session](modules/user_session.md)
242. [models___init__](modules/models___init__.md)
243. [catalog](modules/catalog.md)
244. [database_migration_canonical](modules/database_migration_canonical.md)
245. [source](modules/source.md)
246. [transfer](modules/transfer.md)
247. [cli_database_migration](modules/cli_database_migration.md)
248. [database_migration___init__](modules/database_migration___init__.md)
249. [migrations_env](modules/migrations_env.md)
250. [accepted_prerequisites](modules/accepted_prerequisites.md)
251. [admin_elevation](modules/admin_elevation.md)
252. [admin_key_usage](modules/admin_key_usage.md)
253. [agent_profile_catalog_service](modules/agent_profile_catalog_service.md)
254. [calendar_rules](modules/calendar_rules.md)
255. [calendar_service](modules/calendar_service.md)
256. [calendars](modules/calendars.md)
257. [capacity_adjustments](modules/capacity_adjustments.md)
258. [capacity_service](modules/capacity_service.md)
259. [routers_capacity](modules/routers_capacity.md)
260. [delivery_dependency_service](modules/delivery_dependency_service.md)
261. [delivery_merge_gate](modules/delivery_merge_gate.md)
262. [delivery_metrics_service](modules/delivery_metrics_service.md)
263. [dependency_order](modules/dependency_order.md)
264. [discussion_service](modules/discussion_service.md)
265. [execution_planning_window](modules/execution_planning_window.md)
266. [agent_deletion](modules/agent_deletion.md)
267. [allocation_removal](modules/allocation_removal.md)
268. [identity_service](modules/identity_service.md)
269. [import_planning_service](modules/import_planning_service.md)
270. [iteration_date_move](modules/iteration_date_move.md)
271. [iteration_service](modules/iteration_service.md)
272. [iterations](modules/iterations.md)
273. [label_service](modules/label_service.md)
274. [labels](modules/labels.md)
275. [manual_provenance_service](modules/manual_provenance_service.md)
276. [merge_approval_service](modules/merge_approval_service.md)
277. [model_binding_cleanup](modules/model_binding_cleanup.md)
278. [model_catalog_cleanup](modules/model_catalog_cleanup.md)
279. [native_session_service](modules/native_session_service.md)
280. [pm_harness_service](modules/pm_harness_service.md)
281. [pm_ownership_service](modules/pm_ownership_service.md)
282. [profile_merge_service](modules/profile_merge_service.md)
283. [release_deployment_service](modules/release_deployment_service.md)
284. [saved_view_service](modules/saved_view_service.md)
285. [scheduling_rules_service](modules/scheduling_rules_service.md)
286. [routers_scheduling_rules](modules/routers_scheduling_rules.md)
287. [session_service](modules/session_service.md)
288. [http_authority](modules/http_authority.md)
289. [routers_identity](modules/routers_identity.md)
290. [saved_views](modules/saved_views.md)
291. [routers_session](modules/routers_session.md)
292. [services_operating_teams](modules/services_operating_teams.md)
293. [routers_operating_teams](modules/routers_operating_teams.md)
294. [task_approval_service](modules/task_approval_service.md)
295. [task_context_revision_service](modules/task_context_revision_service.md)
296. [task_display_state](modules/task_display_state.md)
297. [task_hierarchy_service](modules/task_hierarchy_service.md)
298. [task_postponement_service](modules/task_postponement_service.md)
299. [task_reactivation_service](modules/task_reactivation_service.md)
300. [task_recovery_service](modules/task_recovery_service.md)
301. [task_review_projection](modules/task_review_projection.md)
302. [task_brief_service](modules/task_brief_service.md)
303. [task_domain_service](modules/task_domain_service.md)
304. [task_replacement_service](modules/task_replacement_service.md)
305. [task_root_blocker_service](modules/task_root_blocker_service.md)
306. [task_routing_service](modules/task_routing_service.md)
307. [task_timeline_service](modules/task_timeline_service.md)
308. [team_eligibility](modules/team_eligibility.md)
309. [team_service](modules/team_service.md)
310. [routers_team](modules/routers_team.md)
311. [assignee_recommendation_service](modules/assignee_recommendation_service.md)
312. [snapshot_service](modules/snapshot_service.md)
313. [plan_share_service](modules/plan_share_service.md)
314. [plan_shares](modules/plan_shares.md)
315. [template_service](modules/template_service.md)
316. [templates](modules/templates.md)
317. [time_entry_service](modules/time_entry_service.md)
318. [time_report_service](modules/time_report_service.md)
319. [services_work_metrics](modules/services_work_metrics.md)
320. [capacity_transfers](modules/capacity_transfers.md)
321. [import_parser](modules/import_parser.md)
322. [url_policy](modules/url_policy.md)
323. [schemas_external_link](modules/schemas_external_link.md)
324. [schemas_outbound_webhook](modules/schemas_outbound_webhook.md)
325. [schemas_request_source](modules/schemas_request_source.md)
326. [review_provenance](modules/review_provenance.md)
327. [system_settings_service](modules/system_settings_service.md)
328. [routers_system_settings](modules/routers_system_settings.md)
329. [email_settings_service](modules/email_settings_service.md)
330. [routers_email_settings](modules/routers_email_settings.md)
331. [notification_service](modules/notification_service.md)
332. [outbound_webhook_service](modules/outbound_webhook_service.md)
333. [worker](modules/worker.md)
334. [outbound_webhooks](modules/outbound_webhooks.md)
335. [external_link_service](modules/external_link_service.md)
336. [github_status_service](modules/github_status_service.md)
337. [github_reconciliation_service](modules/github_reconciliation_service.md)
338. [request_source_service](modules/request_source_service.md)
339. [request_sources](modules/request_sources.md)
340. [project_service](modules/project_service.md)
341. [task_status_service](modules/task_status_service.md)
342. [team_transition](modules/team_transition.md)
343. [source_link_policy](modules/source_link_policy.md)
344. [schemas_task](modules/schemas_task.md)
345. [schemas_gantt](modules/schemas_gantt.md)
346. [schemas_task_postponement](modules/schemas_task_postponement.md)
347. [task_detail](modules/task_detail.md)
348. [schemas_triage](modules/schemas_triage.md)
349. [schemas___init__](modules/schemas___init__.md)
350. [schemas_agent](modules/schemas_agent.md)
351. [agent_run_read](modules/agent_run_read.md)
352. [schemas_runtime_observation](modules/schemas_runtime_observation.md)
353. [agent_readiness](modules/agent_readiness.md)
354. [agent_definition_gaps](modules/agent_definition_gaps.md)
355. [llm_service](modules/llm_service.md)
356. [pipeline_filters](modules/pipeline_filters.md)
357. [runtime_observation_service](modules/runtime_observation_service.md)
358. [task_detail_service](modules/task_detail_service.md)
359. [task_import_service](modules/task_import_service.md)
360. [task_service](modules/task_service.md)
361. [export](modules/export.md)
362. [snapshots](modules/snapshots.md)
363. [agent_routing_observability](modules/agent_routing_observability.md)
364. [agent_service](modules/agent_service.md)
365. [iteration_publish](modules/iteration_publish.md)
366. [iteration_dispatch](modules/iteration_dispatch.md)
367. [iteration_release](modules/iteration_release.md)
368. [iteration_review](modules/iteration_review.md)
369. [iteration_supervisor](modules/iteration_supervisor.md)
370. [agent_skill_bundles](modules/agent_skill_bundles.md)
371. [agent_dispatchability](modules/agent_dispatchability.md)
372. [agent_model_catalog_service](modules/agent_model_catalog_service.md)
373. [agent_routing_service](modules/agent_routing_service.md)
374. [agent_team_setup_service](modules/agent_team_setup_service.md)
375. [demo_workspace](modules/demo_workspace.md)
376. [autonomy_work_package_service](modules/autonomy_work_package_service.md)
377. [backlog_snapshot_service](modules/backlog_snapshot_service.md)
378. [execution_reconciliation](modules/execution_reconciliation.md)
379. [execution_usage_service](modules/execution_usage_service.md)
380. [agent_run_read_service](modules/agent_run_read_service.md)
381. [github_status_automation_service](modules/github_status_automation_service.md)
382. [hierarchy_repair_service](modules/hierarchy_repair_service.md)
383. [maintenance_window_service](modules/maintenance_window_service.md)
384. [maintenance_windows](modules/maintenance_windows.md)
385. [model_card_service](modules/model_card_service.md)
386. [pipeline_read_service](modules/pipeline_read_service.md)
387. [release_service](modules/release_service.md)
388. [projects](modules/projects.md)
389. [project_github_repository_service](modules/project_github_repository_service.md)
390. [services_review_evidence](modules/services_review_evidence.md)
391. [routing_qualification_key_service](modules/routing_qualification_key_service.md)
392. [routing_calibration_contract_service](modules/routing_calibration_contract_service.md)
393. [scheduler_service](modules/scheduler_service.md)
394. [routers_gantt](modules/routers_gantt.md)
395. [routers_llm](modules/routers_llm.md)
396. [agent_planning_service](modules/agent_planning_service.md)
397. [planning_window_reconciliation](modules/planning_window_reconciliation.md)
398. [retained_planning_output](modules/retained_planning_output.md)
399. [supplier_quota_service](modules/supplier_quota_service.md)
400. [quota_coverage](modules/quota_coverage.md)
401. [quota_planning](modules/quota_planning.md)
402. [supplier_capacity_service](modules/supplier_capacity_service.md)
403. [supplier_limit_service](modules/supplier_limit_service.md)
404. [supplier_run_service](modules/supplier_run_service.md)
405. [services_task_model_choice](modules/services_task_model_choice.md)
406. [routers_task_domain](modules/routers_task_domain.md)
407. [delivery_dependencies](modules/delivery_dependencies.md)
408. [routers_discussion](modules/routers_discussion.md)
409. [time_entries](modules/time_entries.md)
410. [triage_service](modules/triage_service.md)
411. [routers_triage](modules/routers_triage.md)
412. [agent_work_service](modules/agent_work_service.md)
413. [mcp_agent_tools](modules/mcp_agent_tools.md)
414. [mcp_server](modules/mcp_server.md)
415. [routers_agent](modules/routers_agent.md)
416. [routers_agent_planning](modules/routers_agent_planning.md)
417. [agent_catalog](modules/agent_catalog.md)
418. [supplier_accounts](modules/supplier_accounts.md)
419. [github_webhook_service](modules/github_webhook_service.md)
420. [routers_github](modules/routers_github.md)
421. [task_bulk_operation_service](modules/task_bulk_operation_service.md)
422. [tasks](modules/tasks.md)
423. [team_cleanup](modules/team_cleanup.md)
424. [web_intake_service](modules/web_intake_service.md)
425. [routers_intake](modules/routers_intake.md)
426. [app_main](modules/app_main.md)
427. [routers___init__](modules/routers___init__.md)
428. [test_autonomy_foundation](modules/test_autonomy_foundation.md)
429. [test_autonomy_migrations](modules/test_autonomy_migrations.md)
430. [test_server_acceptance](modules/test_server_acceptance.md)
431. [test_acceptance_artifacts](modules/test_acceptance_artifacts.md)
432. [test_work_package_service](modules/test_work_package_service.md)
433. [test_database_configuration](modules/test_database_configuration.md)
434. [test_deployment_topology](modules/test_deployment_topology.md)
435. [test_observability](modules/test_observability.md)
436. [test_postgresql_documentation](modules/test_postgresql_documentation.md)
437. [test_query_boundaries](modules/test_query_boundaries.md)
438. [test_runtime_policy](modules/test_runtime_policy.md)
439. [test_schema_behavior](modules/test_schema_behavior.md)
440. [test_wal_archive_retention](modules/test_wal_archive_retention.md)
441. [test_cutover_evidence](modules/test_cutover_evidence.md)
442. [test_documentation_boundary](modules/test_documentation_boundary.md)
443. [test_postgresql_closeout](modules/test_postgresql_closeout.md)
444. [test_postgresql_transfer](modules/test_postgresql_transfer.md)
445. [test_source_preflight](modules/test_source_preflight.md)
446. [test_transfer_catalog](modules/test_transfer_catalog.md)
447. [postgresql_migrations_env](modules/postgresql_migrations_env.md)
448. [0001_wave0_probe](modules/0001_wave0_probe.md)
449. [test_admin_key_usage_migration](modules/test_admin_key_usage_migration.md)
450. [test_admin_step_up_migration](modules/test_admin_step_up_migration.md)
451. [test_catalog_effort_migration](modules/test_catalog_effort_migration.md)
452. [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md)
453. [test_initial_schema](modules/test_initial_schema.md)
454. [test_migration_chain_order](modules/test_migration_chain_order.md)
455. [test_model_archive_migration](modules/test_model_archive_migration.md)
456. [test_model_cards_migration](modules/test_model_cards_migration.md)
457. [test_person_merge_approval_migration](modules/test_person_merge_approval_migration.md)
458. [test_profile_merge_tombstone_migration](modules/test_profile_merge_tombstone_migration.md)
459. [test_project_github_repositories_migration](modules/test_project_github_repositories_migration.md)
460. [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md)
461. [test_release_deployment_migration](modules/test_release_deployment_migration.md)
462. [test_release_move_archive_migration](modules/test_release_move_archive_migration.md)
463. [test_review_record_kind_migration](modules/test_review_record_kind_migration.md)
464. [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md)
465. [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md)
466. [test_run_harness_session_migration](modules/test_run_harness_session_migration.md)
467. [test_runtime_identity_migration](modules/test_runtime_identity_migration.md)
468. [test_task_approvals_migration](modules/test_task_approvals_migration.md)
469. [test_task_postponement_migration](modules/test_task_postponement_migration.md)
470. [test_task_replacement_migration](modules/test_task_replacement_migration.md)
471. [test_task_supersession_migration](modules/test_task_supersession_migration.md)
472. [test_workspace_admin_grant_migration](modules/test_workspace_admin_grant_migration.md)
473. [test_android_cleanup](modules/test_android_cleanup.md)
474. [test_load_seed_postgresql](modules/test_load_seed_postgresql.md)
475. [test_load_tooling](modules/test_load_tooling.md)
476. [test_local_baseline](modules/test_local_baseline.md)
477. [test_routing_evidence](modules/test_routing_evidence.md)
478. [support_authority](modules/support_authority.md)
479. [both_databases](modules/both_databases.md)
480. [support_database](modules/support_database.md)
481. [database_shards](modules/database_shards.md)
482. [delivery](modules/delivery.md)
483. [factories](modules/factories.md)
484. [faults](modules/faults.md)
485. [iteration_cli_child](modules/iteration_cli_child.md)
486. [legacy_iteration](modules/legacy_iteration.md)
487. [test_allocation_identity](modules/test_allocation_identity.md)
488. [test_annual_calendar_migration](modules/test_annual_calendar_migration.md)
489. [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md)
490. [test_profile_identity](modules/test_profile_identity.md)
491. [merge](modules/merge.md)
492. [routes](modules/routes.md)
493. [runtime_peer](modules/runtime_peer.md)
494. [schema](modules/schema.md)
495. [support___init__](modules/support___init__.md)
496. [conftest](modules/conftest.md)
497. [test_postgresql_concurrency](modules/test_postgresql_concurrency.md)
498. [test_postgresql_migrations](modules/test_postgresql_migrations.md)
499. [test_project_identity](modules/test_project_identity.md)
500. [test_project_identity_scope](modules/test_project_identity_scope.md)
501. [test_populated_history_migration](modules/test_populated_history_migration.md)
502. [test_sqlite_migrations](modules/test_sqlite_migrations.md)
503. [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md)
504. [transactions](modules/transactions.md)
505. [test_agent_blocker_reason](modules/test_agent_blocker_reason.md)
506. [test_agent_key_delivery](modules/test_agent_key_delivery.md)
507. [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md)
508. [test_agent_routing_contract](modules/test_agent_routing_contract.md)
509. [test_agent_routing_data](modules/test_agent_routing_data.md)
510. [test_agent_routing_harness](modules/test_agent_routing_harness.md)
511. [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md)
512. [test_agent_routing_migrations](modules/test_agent_routing_migrations.md)
513. [test_agent_routing_observability](modules/test_agent_routing_observability.md)
514. [test_agent_routing_rollout](modules/test_agent_routing_rollout.md)
515. [test_agent_routing_service](modules/test_agent_routing_service.md)
516. [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md)
517. [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md)
518. [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md)
519. [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md)
520. [test_agent_skill_validation_modes](modules/test_agent_skill_validation_modes.md)
521. [test_agent_team_catalog](modules/test_agent_team_catalog.md)
522. [test_agent_team_contract_scripts](modules/test_agent_team_contract_scripts.md)
523. [test_agent_team_manifest_codes](modules/test_agent_team_manifest_codes.md)
524. [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md)
525. [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md)
526. [test_authority_migrations](modules/test_authority_migrations.md)
527. [test_backend_lock_files](modules/test_backend_lock_files.md)
528. [test_capacity_contract](modules/test_capacity_contract.md)
529. [test_catalog_read_scope](modules/test_catalog_read_scope.md)
530. [test_client_address_forwarding](modules/test_client_address_forwarding.md)
531. [test_client_contract](modules/test_client_contract.md)
532. [test_compose_settings_coverage](modules/test_compose_settings_coverage.md)
533. [test_database_harness](modules/test_database_harness.md)
534. [test_delivery_scenarios](modules/test_delivery_scenarios.md)
535. [test_agent_run_start_time](modules/test_agent_run_start_time.md)
536. [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md)
537. [test_agent_discovery_report](modules/test_agent_discovery_report.md)
538. [test_agent_team_setup](modules/test_agent_team_setup.md)
539. [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md)
540. [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md)
541. [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md)
542. [test_analytics_scopes](modules/test_analytics_scopes.md)
543. [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md)
544. [test_delivery_dependencies](modules/test_delivery_dependencies.md)
545. [test_demo_workspace](modules/test_demo_workspace.md)
546. [test_dependency_date_cascade](modules/test_dependency_date_cascade.md)
547. [test_deployment_configuration](modules/test_deployment_configuration.md)
548. [test_deployment_record](modules/test_deployment_record.md)
549. [test_discovery_routes](modules/test_discovery_routes.md)
550. [test_effective_deferral](modules/test_effective_deferral.md)
551. [test_execution_usage](modules/test_execution_usage.md)
552. [test_execution_working_dates](modules/test_execution_working_dates.md)
553. [test_gantt_iteration_project](modules/test_gantt_iteration_project.md)
554. [test_github_reconciliation](modules/test_github_reconciliation.md)
555. [test_github_closure_concurrency](modules/test_github_closure_concurrency.md)
556. [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md)
557. [test_github_release_publication](modules/test_github_release_publication.md)
558. [test_harness_session_metadata](modules/test_harness_session_metadata.md)
559. [test_intake_source_link](modules/test_intake_source_link.md)
560. [test_iteration_hooks](modules/test_iteration_hooks.md)
561. [test_iteration_profiles](modules/test_iteration_profiles.md)
562. [test_iteration_publish](modules/test_iteration_publish.md)
563. [test_iteration_release](modules/test_iteration_release.md)
564. [test_iteration_review](modules/test_iteration_review.md)
565. [test_iteration_supervisor](modules/test_iteration_supervisor.md)
566. [test_iteration_supervisor_prerequisites](modules/test_iteration_supervisor_prerequisites.md)
567. [test_iteration_watch](modules/test_iteration_watch.md)
568. [test_lan_gateway_configuration](modules/test_lan_gateway_configuration.md)
569. [test_llm_service](modules/test_llm_service.md)
570. [test_managed_authority](modules/test_managed_authority.md)
571. [test_admin_step_up](modules/test_admin_step_up.md)
572. [test_agent_admin_session](modules/test_agent_admin_session.md)
573. [test_agent_person_profile_links](modules/test_agent_person_profile_links.md)
574. [test_agent_project_access_notice](modules/test_agent_project_access_notice.md)
575. [test_agent_project_role_grants](modules/test_agent_project_role_grants.md)
576. [test_agent_team_removal](modules/test_agent_team_removal.md)
577. [test_agent_team_runtime_identity_settle](modules/test_agent_team_runtime_identity_settle.md)
578. [test_allocation_recovery](modules/test_allocation_recovery.md)
579. [test_assignment_paging](modules/test_assignment_paging.md)
580. [test_bounded_task_policy](modules/test_bounded_task_policy.md)
581. [test_closed_acceptance_record](modules/test_closed_acceptance_record.md)
582. [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md)
583. [test_identity_lifecycle](modules/test_identity_lifecycle.md)
584. [test_managed_worker_discovery](modules/test_managed_worker_discovery.md)
585. [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md)
586. [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md)
587. [test_metric_matches](modules/test_metric_matches.md)
588. [test_mobile_contract](modules/test_mobile_contract.md)
589. [test_model_card_explorer_converter](modules/test_model_card_explorer_converter.md)
590. [test_model_cards](modules/test_model_cards.md)
591. [test_model_cards_rules](modules/test_model_cards_rules.md)
592. [test_model_catalog_cleanup](modules/test_model_catalog_cleanup.md)
593. [test_agent_deletion](modules/test_agent_deletion.md)
594. [test_model_binding_cleanup](modules/test_model_binding_cleanup.md)
595. [test_mutation_versions](modules/test_mutation_versions.md)
596. [test_native_connections](modules/test_native_connections.md)
597. [test_network_access](modules/test_network_access.md)
598. [test_not_found_error](modules/test_not_found_error.md)
599. [test_observer_sessions](modules/test_observer_sessions.md)
600. [test_agdash_link_provider](modules/test_agdash_link_provider.md)
601. [test_agent_admin_read](modules/test_agent_admin_read.md)
602. [test_agent_admin_read_mcp](modules/test_agent_admin_read_mcp.md)
603. [test_agent_write_route_authority](modules/test_agent_write_route_authority.md)
604. [test_operating_teams](modules/test_operating_teams.md)
605. [test_owner_override_acceptance](modules/test_owner_override_acceptance.md)
606. [test_command_reason_header](modules/test_command_reason_header.md)
607. [test_person_assignment_reads](modules/test_person_assignment_reads.md)
608. [test_person_run_reads](modules/test_person_run_reads.md)
609. [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md)
610. [test_plan_checkpoints](modules/test_plan_checkpoints.md)
611. [test_plan_import_dry_run](modules/test_plan_import_dry_run.md)
612. [test_plan_shares](modules/test_plan_shares.md)
613. [test_planning_input_context](modules/test_planning_input_context.md)
614. [test_planning_issues](modules/test_planning_issues.md)
615. [test_pm_agent_execution_refusal](modules/test_pm_agent_execution_refusal.md)
616. [test_pm_agent_reopen](modules/test_pm_agent_reopen.md)
617. [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md)
618. [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md)
619. [test_postponement_agent_tools](modules/test_postponement_agent_tools.md)
620. [test_process_roles](modules/test_process_roles.md)
621. [test_profile_capacity](modules/test_profile_capacity.md)
622. [test_agent_definition_gaps](modules/test_agent_definition_gaps.md)
623. [test_agent_dispatchability](modules/test_agent_dispatchability.md)
624. [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md)
625. [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md)
626. [test_profile_merge](modules/test_profile_merge.md)
627. [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md)
628. [test_project_review_policy](modules/test_project_review_policy.md)
629. [test_project_working_timezone](modules/test_project_working_timezone.md)
630. [test_projectless_agent_writes](modules/test_projectless_agent_writes.md)
631. [test_public_origin](modules/test_public_origin.md)
632. [test_quota_planning](modules/test_quota_planning.md)
633. [test_readiness_detail](modules/test_readiness_detail.md)
634. [test_readiness_stage](modules/test_readiness_stage.md)
635. [test_record_release_deployment](modules/test_record_release_deployment.md)
636. [test_refusal_next_steps](modules/test_refusal_next_steps.md)
637. [test_rehearsal_ownership](modules/test_rehearsal_ownership.md)
638. [test_release_deployments](modules/test_release_deployments.md)
639. [test_release_move_archive](modules/test_release_move_archive.md)
640. [test_review_harness_sessions](modules/test_review_harness_sessions.md)
641. [test_role_guidance_walkthrough](modules/test_role_guidance_walkthrough.md)
642. [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md)
643. [test_routing_qualification_keys](modules/test_routing_qualification_keys.md)
644. [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md)
645. [test_run_harness_sessions](modules/test_run_harness_sessions.md)
646. [test_runner_lifecycle](modules/test_runner_lifecycle.md)
647. [test_runtime_boundaries](modules/test_runtime_boundaries.md)
648. [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md)
649. [test_runtime_observations](modules/test_runtime_observations.md)
650. [test_saved_dependency_order](modules/test_saved_dependency_order.md)
651. [test_saved_view_service](modules/test_saved_view_service.md)
652. [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md)
653. [test_iteration_dispatch](modules/test_iteration_dispatch.md)
654. [test_iteration_dispatch_merge_prerequisites](modules/test_iteration_dispatch_merge_prerequisites.md)
655. [test_maintenance_window](modules/test_maintenance_window.md)
656. [test_schedule_refusal_explanation](modules/test_schedule_refusal_explanation.md)
657. [test_scheduler_dependencies](modules/test_scheduler_dependencies.md)
658. [test_schedule_preview_allocation](modules/test_schedule_preview_allocation.md)
659. [test_schedule_working_date](modules/test_schedule_working_date.md)
660. [test_scheduler_free_days](modules/test_scheduler_free_days.md)
661. [test_scheduling_rules_storage](modules/test_scheduling_rules_storage.md)
662. [test_server_features](modules/test_server_features.md)
663. [test_settings_read_access](modules/test_settings_read_access.md)
664. [test_shared_member_revisions](modules/test_shared_member_revisions.md)
665. [test_shared_profile_revisions](modules/test_shared_profile_revisions.md)
666. [test_start_on_accepted_prerequisite](modules/test_start_on_accepted_prerequisite.md)
667. [test_review_refusal_causes](modules/test_review_refusal_causes.md)
668. [test_strict_caller_matrix](modules/test_strict_caller_matrix.md)
669. [test_supplier_quota](modules/test_supplier_quota.md)
670. [test_mcp_quota_card_tools](modules/test_mcp_quota_card_tools.md)
671. [test_supplier_cost_limits](modules/test_supplier_cost_limits.md)
672. [test_supplier_run_charges](modules/test_supplier_run_charges.md)
673. [test_quota_coverage](modules/test_quota_coverage.md)
674. [test_supplier_capacity](modules/test_supplier_capacity.md)
675. [test_support_authority](modules/test_support_authority.md)
676. [test_support_routes](modules/test_support_routes.md)
677. [test_task_approvals](modules/test_task_approvals.md)
678. [test_task_domain](modules/test_task_domain.md)
679. [test_acceptance_attribution](modules/test_acceptance_attribution.md)
680. [test_delivery_metrics](modules/test_delivery_metrics.md)
681. [test_human_work_queries](modules/test_human_work_queries.md)
682. [test_task_discussion](modules/test_task_discussion.md)
683. [test_task_domain_integrity](modules/test_task_domain_integrity.md)
684. [test_task_domain_migrations](modules/test_task_domain_migrations.md)
685. [test_task_pagination](modules/test_task_pagination.md)
686. [test_task_postponement](modules/test_task_postponement.md)
687. [test_planning_read_models](modules/test_planning_read_models.md)
688. [test_task_reactivation](modules/test_task_reactivation.md)
689. [test_task_root_blocker](modules/test_task_root_blocker.md)
690. [test_task_routing_consistency](modules/test_task_routing_consistency.md)
691. [test_task_model_choice](modules/test_task_model_choice.md)
692. [test_task_supersession](modules/test_task_supersession.md)
693. [test_task_update_scheduler_dates](modules/test_task_update_scheduler_dates.md)
694. [test_team_directory_cleanup](modules/test_team_directory_cleanup.md)
695. [test_team_member_agent_connected](modules/test_team_member_agent_connected.md)
696. [test_task_assignee_kind](modules/test_task_assignee_kind.md)
697. [test_team_pm_dispatch](modules/test_team_pm_dispatch.md)
698. [test_pm_harnesses_and_ownership](modules/test_pm_harnesses_and_ownership.md)
699. [test_review_provenance](modules/test_review_provenance.md)
700. [test_capacity_adjustments](modules/test_capacity_adjustments.md)
701. [test_capacity_transfers](modules/test_capacity_transfers.md)
702. [test_current_workload_transport](modules/test_current_workload_transport.md)
703. [test_iteration_date_move](modules/test_iteration_date_move.md)
704. [test_iteration_closure](modules/test_iteration_closure.md)
705. [test_publish_over_existing_commitment](modules/test_publish_over_existing_commitment.md)
706. [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
707. [test_routing_preview_focus](modules/test_routing_preview_focus.md)
708. [test_routing_preview_size](modules/test_routing_preview_size.md)
709. [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md)
710. [test_team_pm_recovery](modules/test_team_pm_recovery.md)
711. [test_execution_reconciliation](modules/test_execution_reconciliation.md)
712. [test_pipeline_row_cap](modules/test_pipeline_row_cap.md)
713. [test_release_disconnected_work](modules/test_release_disconnected_work.md)
714. [test_review_provenance_transports](modules/test_review_provenance_transports.md)
715. [test_delivery_merge_gate](modules/test_delivery_merge_gate.md)
716. [test_execution_planning_window](modules/test_execution_planning_window.md)
717. [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md)
718. [test_held_acceptance](modules/test_held_acceptance.md)
719. [test_manual_provenance_record](modules/test_manual_provenance_record.md)
720. [test_manual_review_provenance](modules/test_manual_review_provenance.md)
721. [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md)
722. [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md)
723. [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md)
724. [test_release_review_verdicts](modules/test_release_review_verdicts.md)
725. [test_shadow_review_independence](modules/test_shadow_review_independence.md)
726. [test_strict_delivery_evidence](modules/test_strict_delivery_evidence.md)
727. [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md)
728. [test_task_replacement](modules/test_task_replacement.md)
729. [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md)
730. [test_team_topology_read](modules/test_team_topology_read.md)
731. [test_terminal_task_states](modules/test_terminal_task_states.md)
732. [test_time_entries](modules/test_time_entries.md)
733. [test_time_reports](modules/test_time_reports.md)
734. [test_triage_label_filter](modules/test_triage_label_filter.md)
735. [test_triage_required_fields](modules/test_triage_required_fields.md)
736. [test_trusted_local_agent_authority](modules/test_trusted_local_agent_authority.md)
737. [test_unscheduled_tasks](modules/test_unscheduled_tasks.md)
738. [test_unused_allocation](modules/test_unused_allocation.md)
739. [test_verification_preview_history](modules/test_verification_preview_history.md)
740. [test_verifier_presence](modules/test_verifier_presence.md)
741. [test_work_correctness](modules/test_work_correctness.md)
742. [test_work_delivery_links](modules/test_work_delivery_links.md)
743. [test_workflow_vocabulary](modules/test_workflow_vocabulary.md)
744. [test_workspace_admin_authority](modules/test_workspace_admin_authority.md)
745. [test_admin_key_break_glass](modules/test_admin_key_break_glass.md)
746. [test_principal_roles_listing](modules/test_principal_roles_listing.md)
747. [role_lifecycle_example](modules/role_lifecycle_example.md)
748. [single-page-toolbar](modules/single-page-toolbar.md)
749. [eslint.config](modules/eslint.config.md)
750. [check-bundle-budget](modules/check-bundle-budget.md)
751. [check-query-feedback](modules/check-query-feedback.md)
752. [check-query-feedback.test](modules/check-query-feedback.test.md)
753. [check-tailwind-classes](modules/check-tailwind-classes.md)
754. [check-task-selection-layout](modules/check-task-selection-layout.md)
755. [find-unread-i18n-keys](modules/find-unread-i18n-keys.md)
756. [find-unused-exports](modules/find-unused-exports.md)
757. [adminUnlockOwnership.test](modules/adminUnlockOwnership.test.md)
758. [quotaPlanning](modules/quotaPlanning.md)
759. [Checkbox](modules/Checkbox.md)
760. [CollapsibleSection](modules/CollapsibleSection.md)
761. [DisabledReason](modules/DisabledReason.md)
762. [DisabledControl](modules/DisabledControl.md)
763. [Input](modules/Input.md)
764. [Input.test](modules/Input.test.md)
765. [Select](modules/Select.md)
766. [Textarea](modules/Textarea.md)
767. [buttonStyles](modules/buttonStyles.md)
768. [Button](modules/Button.md)
769. [Button.test](modules/Button.test.md)
770. [ButtonLink](modules/ButtonLink.md)
771. [ButtonLink.test](modules/ButtonLink.test.md)
772. [dialogLayer](modules/dialogLayer.md)
773. [FullscreenWorkspace](modules/FullscreenWorkspace.md)
774. [formControlLabels.test](modules/formControlLabels.test.md)
775. [iconButtonTooltips.test](modules/iconButtonTooltips.test.md)
776. [leaveGuardBypass](modules/leaveGuardBypass.md)
777. [LiveWindowStatus](modules/LiveWindowStatus.md)
778. [WorkFreshness](modules/WorkFreshness.md)
779. [toast](modules/toast.md)
780. [ToastProvider](modules/ToastProvider.md)
781. [ToastProvider.test](modules/ToastProvider.test.md)
782. [unscheduledReason](modules/unscheduledReason.md)
783. [UnscheduledTasks](modules/UnscheduledTasks.md)
784. [AnnualCalendarFields](modules/AnnualCalendarFields.md)
785. [LabelChip](modules/LabelChip.md)
786. [BrandMark](modules/BrandMark.md)
787. [ScopePicker](modules/ScopePicker.md)
788. [commandMenuEvents](modules/commandMenuEvents.md)
789. [setupGuideEvents](modules/setupGuideEvents.md)
790. [ProjectIterationsTab](modules/ProjectIterationsTab.md)
791. [projectPortfolio](modules/projectPortfolio.md)
792. [AccessKeysSummary](modules/AccessKeysSummary.md)
793. [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md)
794. [ConstraintsPanel](modules/ConstraintsPanel.md)
795. [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md)
796. [WithheldValuesNote](modules/WithheldValuesNote.md)
797. [protectedQueryKeys](modules/protectedQueryKeys.md)
798. [settingsFieldLabels](modules/settingsFieldLabels.md)
799. [sharedUnlock](modules/sharedUnlock.md)
800. [ReadOnlyFieldset](modules/ReadOnlyFieldset.md)
801. [AssigneeSelect](modules/AssigneeSelect.md)
802. [claimTime](modules/claimTime.md)
803. [RefusalNextStepNote](modules/RefusalNextStepNote.md)
804. [SortableTaskItem](modules/SortableTaskItem.md)
805. [TaskCreateSections](modules/TaskCreateSections.md)
806. [TaskHeldAcceptance](modules/TaskHeldAcceptance.md)
807. [TaskViewOptions](modules/TaskViewOptions.md)
808. [closedAcceptance](modules/closedAcceptance.md)
809. [AcceptedCriteria](modules/AcceptedCriteria.md)
810. [taskDraftStorage](modules/taskDraftStorage.md)
811. [taskDraftStorage.test](modules/taskDraftStorage.test.md)
812. [taskRowValues](modules/taskRowValues.md)
813. [taskViewSession](modules/taskViewSession.md)
814. [useDraftDismissal](modules/useDraftDismissal.md)
815. [useDraftDismissal.test](modules/useDraftDismissal.test.md)
816. [useTaskSelection](modules/useTaskSelection.md)
817. [AgentQuotaSourceFields](modules/AgentQuotaSourceFields.md)
818. [ConnectionState](modules/ConnectionState.md)
819. [auditedChange](modules/auditedChange.md)
820. [modelCardsModel](modules/modelCardsModel.md)
821. [quotaCoverageModel](modules/quotaCoverageModel.md)
822. [roleAssignmentModes](modules/roleAssignmentModes.md)
823. [FilterBar](modules/FilterBar.md)
824. [InlineEmptyState](modules/InlineEmptyState.md)
825. [MasterProgress](modules/MasterProgress.md)
826. [MasterProgress.test](modules/MasterProgress.test.md)
827. [OverflowMenu](modules/OverflowMenu.md)
828. [PageLayout](modules/PageLayout.md)
829. [PageToolbar.layout.test](modules/PageToolbar.layout.test.md)
830. [PageToolbar](modules/PageToolbar.md)
831. [PageToolbar.test](modules/PageToolbar.test.md)
832. [SectionCard](modules/SectionCard.md)
833. [SegmentedControl](modules/SegmentedControl.md)
834. [Select.test](modules/Select.test.md)
835. [StickyRail](modules/StickyRail.md)
836. [ViewSwitch](modules/ViewSwitch.md)
837. [index](modules/index.md)
838. [tone](modules/tone.md)
839. [projectStatusStyles](modules/projectStatusStyles.md)
840. [projectStatusStyles.test](modules/projectStatusStyles.test.md)
841. [Pill](modules/Pill.md)
842. [StatusSegmentStrip](modules/StatusSegmentStrip.md)
843. [tone.test](modules/tone.test.md)
844. [agentDispatch](modules/agentDispatch.md)
845. [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md)
846. [connectAgent](modules/connectAgent.md)
847. [directoryModel](modules/directoryModel.md)
848. [quotaAdminModel](modules/quotaAdminModel.md)
849. [connectAgent.test](modules/connectAgent.test.md)
850. [manifestCodes](modules/manifestCodes.md)
851. [manifestLocations](modules/manifestLocations.md)
852. [manifestLocations.test](modules/manifestLocations.test.md)
853. [agentTeamSetup_masters](modules/agentTeamSetup_masters.md)
854. [AgentTeamStepList](modules/AgentTeamStepList.md)
855. [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md)
856. [runtimeOfMember.test](modules/runtimeOfMember.test.md)
857. [statusScopes](modules/statusScopes.md)
858. [statusScopes.test](modules/statusScopes.test.md)
859. [firstRunSteps](modules/firstRunSteps.md)
860. [getStartedVisibility](modules/getStartedVisibility.md)
861. [sampleProject.fixture](modules/sampleProject.fixture.md)
862. [sampleProjectStore](modules/sampleProjectStore.md)
863. [setupReturn](modules/setupReturn.md)
864. [ElevationComplete](modules/ElevationComplete.md)
865. [accountMenuRow](modules/accountMenuRow.md)
866. [adminState](modules/adminState.md)
867. [credentialRemount](modules/credentialRemount.md)
868. [identityContext](modules/identityContext.md)
869. [IdentityBanners](modules/IdentityBanners.md)
870. [adminUnlockPath](modules/adminUnlockPath.md)
871. [useProjectEditAccess](modules/useProjectEditAccess.md)
872. [useReadOnly](modules/useReadOnly.md)
873. [mutationFeedback](modules/mutationFeedback.md)
874. [overviewTaskThread](modules/overviewTaskThread.md)
875. [planningMasters_masters](modules/planningMasters_masters.md)
876. [planningMasters_masters.test](modules/planningMasters_masters.test.md)
877. [planningReturn](modules/planningReturn.md)
878. [planCheckpoints](modules/planCheckpoints.md)
879. [planCheckpoints.test](modules/planCheckpoints.test.md)
880. [planningTaskIssues](modules/planningTaskIssues.md)
881. [atRiskReasons](modules/atRiskReasons.md)
882. [AtRiskTaskReasons](modules/AtRiskTaskReasons.md)
883. [planningTaskIssues.test](modules/planningTaskIssues.test.md)
884. [scheduleEvidence](modules/scheduleEvidence.md)
885. [useIterationPanels](modules/useIterationPanels.md)
886. [scopeStore](modules/scopeStore.md)
887. [taskTransitions](modules/taskTransitions.md)
888. [taskTransitions.test](modules/taskTransitions.test.md)
889. [useLiveWindow](modules/useLiveWindow.md)
890. [workQueryFreshness](modules/workQueryFreshness.md)
891. [WorkRefreshStatus](modules/WorkRefreshStatus.md)
892. [workQueryFreshness.test](modules/workQueryFreshness.test.md)
893. [useAdminAccess](modules/useAdminAccess.md)
894. [useAdminView](modules/useAdminView.md)
895. [AdminUnlockButton](modules/AdminUnlockButton.md)
896. [AdminViewIndicator](modules/AdminViewIndicator.md)
897. [ReadOnlySessionFieldset](modules/ReadOnlySessionFieldset.md)
898. [Modal](modules/Modal.md)
899. [ConfirmDialog](modules/ConfirmDialog.md)
900. [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md)
901. [useConfirmDialog](modules/useConfirmDialog.md)
902. [SettingsUnsavedBar](modules/SettingsUnsavedBar.md)
903. [DraftDismissalDialog](modules/DraftDismissalDialog.md)
904. [AuditedChangeDialog](modules/AuditedChangeDialog.md)
905. [QuotaChangeDialog](modules/QuotaChangeDialog.md)
906. [SlideOverDrawer](modules/SlideOverDrawer.md)
907. [useAdminView.test](modules/useAdminView.test.md)
908. [SystemLanguageProvider](modules/SystemLanguageProvider.md)
909. [adminView](modules/adminView.md)
910. [agentTeamSetup.ru](modules/agentTeamSetup.ru.md)
911. [emptyStates](modules/emptyStates.md)
912. [emptyStates.test](modules/emptyStates.test.md)
913. [firstRun](modules/firstRun.md)
914. [landing.en](modules/landing.en.md)
915. [landing.ru](modules/landing.ru.md)
916. [literals.ru](modules/literals.ru.md)
917. [modelSelection.ru](modules/modelSelection.ru.md)
918. [operatingTeams.en](modules/operatingTeams.en.md)
919. [operatingTeams.ru](modules/operatingTeams.ru.md)
920. [pagination](modules/pagination.md)
921. [plan.ru](modules/plan.ru.md)
922. [planSchedule](modules/planSchedule.md)
923. [planWork](modules/planWork.md)
924. [planningInputMessages](modules/planningInputMessages.md)
925. [quotaAdmin.en](modules/quotaAdmin.en.md)
926. [quotaAdmin.ru](modules/quotaAdmin.ru.md)
927. [surfaces.ru](modules/surfaces.ru.md)
928. [teamwork.en](modules/teamwork.en.md)
929. [teamwork.ru](modules/teamwork.ru.md)
930. [timeEntries](modules/timeEntries.md)
931. [resources.en](modules/resources.en.md)
932. [agentDispatch.test](modules/agentDispatch.test.md)
933. [englishNames.test](modules/englishNames.test.md)
934. [i18n](modules/i18n.md)
935. [settingsFieldLabels.test](modules/settingsFieldLabels.test.md)
936. [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md)
937. [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md)
938. [triageUtils](modules/triageUtils.md)
939. [StatusPill](modules/StatusPill.md)
940. [TriageToolbar](modules/TriageToolbar.md)
941. [triageUtils.test](modules/triageUtils.test.md)
942. [dateLocale](modules/dateLocale.md)
943. [InteractiveCalendar](modules/InteractiveCalendar.md)
944. [planWork.test](modules/planWork.test.md)
945. [resources.ru](modules/resources.ru.md)
946. [directoryModel.test](modules/directoryModel.test.md)
947. [manifestCodes.test](modules/manifestCodes.test.md)
948. [formatsAndWording.test](modules/formatsAndWording.test.md)
949. [i18n.test](modules/i18n.test.md)
950. [nextStepKinds.test](modules/nextStepKinds.test.md)
951. [russianNames.test](modules/russianNames.test.md)
952. [schedulingDisplay](modules/schedulingDisplay.md)
953. [seedDisplay](modules/seedDisplay.md)
954. [SavedViewsControl](modules/SavedViewsControl.md)
955. [seedDisplay.test](modules/seedDisplay.test.md)
956. [workflowVocabulary.test](modules/workflowVocabulary.test.md)
957. [destinations](modules/destinations.md)
958. [legacyPaths](modules/legacyPaths.md)
959. [LegacyRedirect](modules/LegacyRedirect.md)
960. [CalendarRedirect.test](modules/CalendarRedirect.test.md)
961. [LegacyRedirect.test](modules/LegacyRedirect.test.md)
962. [legacyPaths.check.test](modules/legacyPaths.check.test.md)
963. [routeModules](modules/routeModules.md)
964. [DocumentMetadata](modules/DocumentMetadata.md)
965. [destinations.test](modules/destinations.test.md)
966. [helpContexts](modules/helpContexts.md)
967. [helpContexts.test](modules/helpContexts.test.md)
968. [scopeParams](modules/scopeParams.md)
969. [namedIteration](modules/namedIteration.md)
970. [namedIteration.test](modules/namedIteration.test.md)
971. [workScope](modules/workScope.md)
972. [useScopeLink](modules/useScopeLink.md)
973. [UndispatchableAgentRows](modules/UndispatchableAgentRows.md)
974. [Breadcrumbs](modules/Breadcrumbs.md)
975. [RouteErrorBoundary](modules/RouteErrorBoundary.md)
976. [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md)
977. [PlanReturnBar](modules/PlanReturnBar.md)
978. [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md)
979. [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md)
980. [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md)
981. [SetupReturnBar](modules/SetupReturnBar.md)
982. [useScopeLink.test](modules/useScopeLink.test.md)
983. [workScope.test](modules/workScope.test.md)
984. [scopeParams.check.test](modules/scopeParams.check.test.md)
985. [teamRecords](modules/teamRecords.md)
986. [TeamRecordLink](modules/TeamRecordLink.md)
987. [workspaces](modules/workspaces.md)
988. [workspaces.test](modules/workspaces.test.md)
989. [LandingPage](modules/LandingPage.md)
990. [NotFoundPage](modules/NotFoundPage.md)
991. [healthService](modules/healthService.md)
992. [SystemHealthPanel](modules/SystemHealthPanel.md)
993. [stepUp](modules/stepUp.md)
994. [iterationStore](modules/iterationStore.md)
995. [iterationStore.test](modules/iterationStore.test.md)
996. [themeStore](modules/themeStore.md)
997. [BareLayout](modules/BareLayout.md)
998. [colorRoles.test](modules/colorRoles.test.md)
999. [planning-masters.test](modules/planning-masters.test.md)
1000. [accessibilityInvariants](modules/accessibilityInvariants.md)
1001. [adminAccessMock](modules/adminAccessMock.md)
1002. [apiContract](modules/apiContract.md)
1003. [modelAwareRouting](modules/modelAwareRouting.md)
1004. [taskDetail](modules/taskDetail.md)
1005. [identityFixtures](modules/identityFixtures.md)
1006. [adminSession](modules/adminSession.md)
1007. [lintRules.test](modules/lintRules.test.md)
1008. [pageChrome](modules/pageChrome.md)
1009. [renderWithProviders](modules/renderWithProviders.md)
1010. [AdminViewIndicator.test](modules/AdminViewIndicator.test.md)
1011. [DisabledControl.test](modules/DisabledControl.test.md)
1012. [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md)
1013. [UnscheduledTasks.test](modules/UnscheduledTasks.test.md)
1014. [BareLayout.test](modules/BareLayout.test.md)
1015. [PlanReturnBar.test](modules/PlanReturnBar.test.md)
1016. [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md)
1017. [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md)
1018. [SettingsUnsavedBar.test](modules/SettingsUnsavedBar.test.md)
1019. [RefusalNextStepNote.test](modules/RefusalNextStepNote.test.md)
1020. [FilterBar.test](modules/FilterBar.test.md)
1021. [OverflowMenu.test](modules/OverflowMenu.test.md)
1022. [PageLayout.test](modules/PageLayout.test.md)
1023. [ViewSwitch.test](modules/ViewSwitch.test.md)
1024. [useReadOnly.test](modules/useReadOnly.test.md)
1025. [LandingPage.test](modules/LandingPage.test.md)
1026. [renderWithProviders.test](modules/renderWithProviders.test.md)
1027. [routeRegistry](modules/routeRegistry.md)
1028. [setup](modules/setup.md)
1029. [taskServiceMock](modules/taskServiceMock.md)
1030. [types_agent](modules/types_agent.md)
1031. [analyticsScope](modules/analyticsScope.md)
1032. [types_calendar](modules/types_calendar.md)
1033. [deliveryMetrics](modules/deliveryMetrics.md)
1034. [emailSettings](modules/emailSettings.md)
1035. [executionUsage](modules/executionUsage.md)
1036. [types_gantt](modules/types_gantt.md)
1037. [types_github](modules/types_github.md)
1038. [types_iteration](modules/types_iteration.md)
1039. [types_label](modules/types_label.md)
1040. [outboundWebhook](modules/outboundWebhook.md)
1041. [types_project](modules/types_project.md)
1042. [quota](modules/quota.md)
1043. [types_release](modules/types_release.md)
1044. [requestSource](modules/requestSource.md)
1045. [savedView](modules/savedView.md)
1046. [schedulingRules](modules/schedulingRules.md)
1047. [EffortModifierCard](modules/EffortModifierCard.md)
1048. [EffortModifierCard.test](modules/EffortModifierCard.test.md)
1049. [SchedulingPassCard](modules/SchedulingPassCard.md)
1050. [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md)
1051. [supplierQuota](modules/supplierQuota.md)
1052. [systemSettings](modules/systemSettings.md)
1053. [types_task](modules/types_task.md)
1054. [types_team](modules/types_team.md)
1055. [types_template](modules/types_template.md)
1056. [types_triage](modules/types_triage.md)
1057. [workMetrics](modules/workMetrics.md)
1058. [agentAccess](modules/agentAccess.md)
1059. [useAgentAccess](modules/useAgentAccess.md)
1060. [commandReason](modules/commandReason.md)
1061. [commandReason.test](modules/commandReason.test.md)
1062. [copyText](modules/copyText.md)
1063. [CopyableBlock](modules/CopyableBlock.md)
1064. [copyText.test](modules/copyText.test.md)
1065. [focusLifecycle](modules/focusLifecycle.md)
1066. [focusLifecycle.test](modules/focusLifecycle.test.md)
1067. [formatDate](modules/formatDate.md)
1068. [AgentAdminSessionBanner](modules/AgentAdminSessionBanner.md)
1069. [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md)
1070. [ReleaseDeploymentHistory](modules/ReleaseDeploymentHistory.md)
1071. [ModelCatalog](modules/ModelCatalog.md)
1072. [ModelBindings](modules/ModelBindings.md)
1073. [RuntimeIdentity](modules/RuntimeIdentity.md)
1074. [TriageRow](modules/TriageRow.md)
1075. [planEvidence](modules/planEvidence.md)
1076. [graphLimitError](modules/graphLimitError.md)
1077. [modelRouting](modules/modelRouting.md)
1078. [RoutingCandidateComparison](modules/RoutingCandidateComparison.md)
1079. [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md)
1080. [modelRouting.test](modules/modelRouting.test.md)
1081. [safeUrl](modules/safeUrl.md)
1082. [sessionMode](modules/sessionMode.md)
1083. [apiError](modules/apiError.md)
1084. [QueryState](modules/QueryState.md)
1085. [StaffingRoster](modules/StaffingRoster.md)
1086. [OperatingTeamField](modules/OperatingTeamField.md)
1087. [taskEditorContract](modules/taskEditorContract.md)
1088. [TaskBriefEditor](modules/TaskBriefEditor.md)
1089. [TaskBriefEditor.test](modules/TaskBriefEditor.test.md)
1090. [TriageDraftPreview](modules/TriageDraftPreview.md)
1091. [TriageSuggestions](modules/TriageSuggestions.md)
1092. [MutationSuccessFeedback](modules/MutationSuccessFeedback.md)
1093. [mutationFeedback.test](modules/mutationFeedback.test.md)
1094. [adminAccess](modules/adminAccess.md)
1095. [api](modules/api.md)
1096. [identityService](modules/identityService.md)
1097. [AdminKeyUsagePanel](modules/AdminKeyUsagePanel.md)
1098. [AdminKeyUsagePanel.test](modules/AdminKeyUsagePanel.test.md)
1099. [AdminMembersPanel](modules/AdminMembersPanel.md)
1100. [AdminMembersPanel.test](modules/AdminMembersPanel.test.md)
1101. [ConnectedReadersPanel](modules/ConnectedReadersPanel.md)
1102. [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md)
1103. [LocalAdminCodeForm](modules/LocalAdminCodeForm.md)
1104. [AdminAccessPanel](modules/AdminAccessPanel.md)
1105. [useAdminUnlock](modules/useAdminUnlock.md)
1106. [AdminLockedSurface](modules/AdminLockedSurface.md)
1107. [AdminLockedSurface.test](modules/AdminLockedSurface.test.md)
1108. [AdminAccessGate](modules/AdminAccessGate.md)
1109. [AgentAdminSession.test](modules/AgentAdminSession.test.md)
1110. [AdminAccessGate.test](modules/AdminAccessGate.test.md)
1111. [AdminAccessPanel.test](modules/AdminAccessPanel.test.md)
1112. [StepUpPrompt](modules/StepUpPrompt.md)
1113. [StepUpPrompt.test](modules/StepUpPrompt.test.md)
1114. [NativeConnectionPage](modules/NativeConnectionPage.md)
1115. [NativeConnectionPage.test](modules/NativeConnectionPage.test.md)
1116. [agentService](modules/agentService.md)
1117. [AgentTeamRemovalDialog](modules/AgentTeamRemovalDialog.md)
1118. [AgentWaitingRemovalDialog](modules/AgentWaitingRemovalDialog.md)
1119. [ConnectionSteps](modules/ConnectionSteps.md)
1120. [ConnectionSteps.test](modules/ConnectionSteps.test.md)
1121. [PMHarnessPanel](modules/PMHarnessPanel.md)
1122. [teamQueries](modules/teamQueries.md)
1123. [IdentityChangeRemedy](modules/IdentityChangeRemedy.md)
1124. [IdentityChangeRemedy.test](modules/IdentityChangeRemedy.test.md)
1125. [useDirectoryTeams](modules/useDirectoryTeams.md)
1126. [useAgentTeamReadiness](modules/useAgentTeamReadiness.md)
1127. [useWaitingAgents](modules/useWaitingAgents.md)
1128. [agentService.contract.test](modules/agentService.contract.test.md)
1129. [agentService.refusal.test](modules/agentService.refusal.test.md)
1130. [agentService.test](modules/agentService.test.md)
1131. [api.stepUp.test](modules/api.stepUp.test.md)
1132. [deliveryMetricsService](modules/deliveryMetricsService.md)
1133. [discussionService](modules/discussionService.md)
1134. [TaskDiscussion](modules/TaskDiscussion.md)
1135. [TaskDiscussion.test](modules/TaskDiscussion.test.md)
1136. [emailSettingsService](modules/emailSettingsService.md)
1137. [executionUsageService](modules/executionUsageService.md)
1138. [ExecutionUsagePanel](modules/ExecutionUsagePanel.md)
1139. [ganttService](modules/ganttService.md)
1140. [ganttService.test](modules/ganttService.test.md)
1141. [githubService](modules/githubService.md)
1142. [labelService](modules/labelService.md)
1143. [LabelSelector](modules/LabelSelector.md)
1144. [operatingTeamService](modules/operatingTeamService.md)
1145. [iterationImportMapping](modules/iterationImportMapping.md)
1146. [iterationImportMapping.test](modules/iterationImportMapping.test.md)
1147. [useOperatingTeamChoices](modules/useOperatingTeamChoices.md)
1148. [outboundWebhookService](modules/outboundWebhookService.md)
1149. [planShareService](modules/planShareService.md)
1150. [PlanShareSection](modules/PlanShareSection.md)
1151. [PlanShareSection.test](modules/PlanShareSection.test.md)
1152. [PlanSharePage](modules/PlanSharePage.md)
1153. [PlanSharePage.test](modules/PlanSharePage.test.md)
1154. [planningInputService](modules/planningInputService.md)
1155. [usePlanningObservation](modules/usePlanningObservation.md)
1156. [PlanningInputBoundary](modules/PlanningInputBoundary.md)
1157. [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md)
1158. [calendarService](modules/calendarService.md)
1159. [WorkCalendarSettings](modules/WorkCalendarSettings.md)
1160. [InteractiveCalendar.test](modules/InteractiveCalendar.test.md)
1161. [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md)
1162. [PersonCapacity](modules/PersonCapacity.md)
1163. [PersonCapacity.test](modules/PersonCapacity.test.md)
1164. [exportService](modules/exportService.md)
1165. [iterationService](modules/iterationService.md)
1166. [CapacityIssueList](modules/CapacityIssueList.md)
1167. [CapacityIssueList.test](modules/CapacityIssueList.test.md)
1168. [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md)
1169. [planProgress.test](modules/planProgress.test.md)
1170. [planningNavigationInvalidation](modules/planningNavigationInvalidation.md)
1171. [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md)
1172. [useWorkScope](modules/useWorkScope.md)
1173. [useAnalyticsScope](modules/useAnalyticsScope.md)
1174. [DeliveryAnalytics](modules/DeliveryAnalytics.md)
1175. [useWorkScope.test](modules/useWorkScope.test.md)
1176. [workspaceQueryPolicy](modules/workspaceQueryPolicy.md)
1177. [IdentityProvider](modules/IdentityProvider.md)
1178. [useLiveWindow.test](modules/useLiveWindow.test.md)
1179. [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md)
1180. [planningInputService.test](modules/planningInputService.test.md)
1181. [projectService](modules/projectService.md)
1182. [useStaffingRoster](modules/useStaffingRoster.md)
1183. [IterationForm](modules/IterationForm.md)
1184. [IterationEditorDrawer](modules/IterationEditorDrawer.md)
1185. [IterationForm.test](modules/IterationForm.test.md)
1186. [IterationImportDialog](modules/IterationImportDialog.md)
1187. [ScopeBar](modules/ScopeBar.md)
1188. [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md)
1189. [ScopeBar.test](modules/ScopeBar.test.md)
1190. [AddMilestoneModal](modules/AddMilestoneModal.md)
1191. [ProjectIterationsSection](modules/ProjectIterationsSection.md)
1192. [ProjectIterationsSection.test](modules/ProjectIterationsSection.test.md)
1193. [SetDatesPopover](modules/SetDatesPopover.md)
1194. [GitHubSettingsPanel](modules/GitHubSettingsPanel.md)
1195. [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md)
1196. [PMProjectOwnership](modules/PMProjectOwnership.md)
1197. [CreateProjectModal](modules/CreateProjectModal.md)
1198. [FirstRunLanding](modules/FirstRunLanding.md)
1199. [FirstRunLanding.test](modules/FirstRunLanding.test.md)
1200. [useFirstRunProgress](modules/useFirstRunProgress.md)
1201. [useGetStarted](modules/useGetStarted.md)
1202. [useNextSetupAction](modules/useNextSetupAction.md)
1203. [NextStepEmptyState](modules/NextStepEmptyState.md)
1204. [NextStepEmptyState.test](modules/NextStepEmptyState.test.md)
1205. [releaseService](modules/releaseService.md)
1206. [ReleaseArchiveForm](modules/ReleaseArchiveForm.md)
1207. [ReleaseMoveForm](modules/ReleaseMoveForm.md)
1208. [requestSourceService](modules/requestSourceService.md)
1209. [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md)
1210. [ProjectRequestsTab](modules/ProjectRequestsTab.md)
1211. [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md)
1212. [savedViewService](modules/savedViewService.md)
1213. [schedulingRulesService](modules/schedulingRulesService.md)
1214. [sessionService](modules/sessionService.md)
1215. [snapshotService](modules/snapshotService.md)
1216. [snapshotVersions.test](modules/snapshotVersions.test.md)
1217. [supplierQuotaService](modules/supplierQuotaService.md)
1218. [QuotaCostLimits](modules/QuotaCostLimits.md)
1219. [supplierQuotaService.contract.test](modules/supplierQuotaService.contract.test.md)
1220. [systemSettingsService](modules/systemSettingsService.md)
1221. [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md)
1222. [IdentityProvider.language.test](modules/IdentityProvider.language.test.md)
1223. [taskService](modules/taskService.md)
1224. [NotificationsPanel](modules/NotificationsPanel.md)
1225. [DeliveryDependencies](modules/DeliveryDependencies.md)
1226. [DeliveryDependencies.test](modules/DeliveryDependencies.test.md)
1227. [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md)
1228. [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md)
1229. [ImportTasksModal](modules/ImportTasksModal.md)
1230. [MetricCount](modules/MetricCount.md)
1231. [QuickCapture](modules/QuickCapture.md)
1232. [QuickCapture.test](modules/QuickCapture.test.md)
1233. [TaskApprovalsPanel](modules/TaskApprovalsPanel.md)
1234. [TaskApprovalsPanel.test](modules/TaskApprovalsPanel.test.md)
1235. [TaskContextSummary](modules/TaskContextSummary.md)
1236. [TaskDependencySelector](modules/TaskDependencySelector.md)
1237. [TaskEvidenceHistory](modules/TaskEvidenceHistory.md)
1238. [TaskMergeDialog](modules/TaskMergeDialog.md)
1239. [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md)
1240. [TaskPostponeForm](modules/TaskPostponeForm.md)
1241. [TaskPostponementPanel](modules/TaskPostponementPanel.md)
1242. [TaskRecordAcceptance](modules/TaskRecordAcceptance.md)
1243. [TaskRecordProvenance](modules/TaskRecordProvenance.md)
1244. [TaskReviewHistory](modules/TaskReviewHistory.md)
1245. [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md)
1246. [TaskReviewHistory.test](modules/TaskReviewHistory.test.md)
1247. [TaskTextEditorModal](modules/TaskTextEditorModal.md)
1248. [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md)
1249. [TaskTimelinePanel](modules/TaskTimelinePanel.md)
1250. [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md)
1251. [taskEditorSnapshot](modules/taskEditorSnapshot.md)
1252. [useAgentRowFacts](modules/useAgentRowFacts.md)
1253. [useTaskReviewer](modules/useTaskReviewer.md)
1254. [TaskReviewer](modules/TaskReviewer.md)
1255. [TriageActionModal](modules/TriageActionModal.md)
1256. [TriageList](modules/TriageList.md)
1257. [TriageList.test](modules/TriageList.test.md)
1258. [overviewBacklog](modules/overviewBacklog.md)
1259. [taskDependencyVersions.test](modules/taskDependencyVersions.test.md)
1260. [teamService](modules/teamService.md)
1261. [TeamForm](modules/TeamForm.md)
1262. [TeamForm.test](modules/TeamForm.test.md)
1263. [capacityMutations](modules/capacityMutations.md)
1264. [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md)
1265. [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md)
1266. [VacationManager](modules/VacationManager.md)
1267. [GanttBarInputs](modules/GanttBarInputs.md)
1268. [AssigneePicker](modules/AssigneePicker.md)
1269. [useTaskRowEdits](modules/useTaskRowEdits.md)
1270. [useIterationRowData](modules/useIterationRowData.md)
1271. [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md)
1272. [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md)
1273. [PipelineView](modules/PipelineView.md)
1274. [AgentDeletionDialog](modules/AgentDeletionDialog.md)
1275. [ActorDirectoryBrowser](modules/ActorDirectoryBrowser.md)
1276. [ImportTeamModal](modules/ImportTeamModal.md)
1277. [ImportTeamModal.test](modules/ImportTeamModal.test.md)
1278. [ModelCleanupDialog](modules/ModelCleanupDialog.md)
1279. [ProfileMergeDialog](modules/ProfileMergeDialog.md)
1280. [ProfileMergeDialog.test](modules/ProfileMergeDialog.test.md)
1281. [ProfileSetupKey](modules/ProfileSetupKey.md)
1282. [TeamCleanupDialog](modules/TeamCleanupDialog.md)
1283. [TeamManifestForm](modules/TeamManifestForm.md)
1284. [AgentManifestWorkflow](modules/AgentManifestWorkflow.md)
1285. [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md)
1286. [AgentTeams](modules/AgentTeams.md)
1287. [VacationCsvImport](modules/VacationCsvImport.md)
1288. [sampleProject](modules/sampleProject.md)
1289. [SampleProjectAction](modules/SampleProjectAction.md)
1290. [LocalProfilePicker](modules/LocalProfilePicker.md)
1291. [GetStartedPanel](modules/GetStartedPanel.md)
1292. [AccountMenu](modules/AccountMenu.md)
1293. [UserSessionBadge](modules/UserSessionBadge.md)
1294. [UserSessionBadge.test](modules/UserSessionBadge.test.md)
1295. [IdentityProvider.test](modules/IdentityProvider.test.md)
1296. [assignmentOptions](modules/assignmentOptions.md)
1297. [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md)
1298. [PlanReviewSection](modules/PlanReviewSection.md)
1299. [teamService.contract.test](modules/teamService.contract.test.md)
1300. [templateService](modules/templateService.md)
1301. [TemplateLabelSettings](modules/TemplateLabelSettings.md)
1302. [timeEntryService](modules/timeEntryService.md)
1303. [useTimeEntries](modules/useTimeEntries.md)
1304. [TimeEntriesPanel](modules/TimeEntriesPanel.md)
1305. [TimeEntriesReport](modules/TimeEntriesReport.md)
1306. [TimeEntriesReport.test](modules/TimeEntriesReport.test.md)
1307. [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md)
1308. [timeEntryService.test](modules/timeEntryService.test.md)
1309. [triageService](modules/triageService.md)
1310. [AppSidebar](modules/AppSidebar.md)
1311. [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md)
1312. [AppSidebar.test](modules/AppSidebar.test.md)
1313. [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md)
1314. [TriageDetailPanel](modules/TriageDetailPanel.md)
1315. [TriageConvertSource](modules/TriageConvertSource.md)
1316. [ConvertTriageDrawer](modules/ConvertTriageDrawer.md)
1317. [usePlanningReadiness](modules/usePlanningReadiness.md)
1318. [usePlanningReadiness.test](modules/usePlanningReadiness.test.md)
1319. [planningScope.test](modules/planningScope.test.md)
1320. [taskServiceMock.test](modules/taskServiceMock.test.md)
1321. [workspaceApi](modules/workspaceApi.md)
1322. [pageChrome.test](modules/pageChrome.test.md)
1323. [scopedPageRender.test](modules/scopedPageRender.test.md)
1324. [apiError.personProfile.test](modules/apiError.personProfile.test.md)
1325. [apiError.routing.test](modules/apiError.routing.test.md)
1326. [protectedQueries](modules/protectedQueries.md)
1327. [AssignedAgentsSummary](modules/AssignedAgentsSummary.md)
1328. [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md)
1329. [TaskRoutingPanel](modules/TaskRoutingPanel.md)
1330. [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md)
1331. [AgentAccessPanel](modules/AgentAccessPanel.md)
1332. [AgentAccessPanel.test](modules/AgentAccessPanel.test.md)
1333. [EmailSettingsPanel](modules/EmailSettingsPanel.md)
1334. [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md)
1335. [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md)
1336. [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md)
1337. [QualificationKeysPanel](modules/QualificationKeysPanel.md)
1338. [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md)
1339. [RuntimeConfigSettings](modules/RuntimeConfigSettings.md)
1340. [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md)
1341. [SchedulingRulesSettings](modules/SchedulingRulesSettings.md)
1342. [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md)
1343. [PipelineTaskEvidence](modules/PipelineTaskEvidence.md)
1344. [usePipeline](modules/usePipeline.md)
1345. [usePipelineBoard](modules/usePipelineBoard.md)
1346. [AgentQuotaCoveragePanel](modules/AgentQuotaCoveragePanel.md)
1347. [ConnectSupplierAccount](modules/ConnectSupplierAccount.md)
1348. [ConnectAgentSteps](modules/ConnectAgentSteps.md)
1349. [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md)
1350. [ModelCardsView](modules/ModelCardsView.md)
1351. [ModelCardManagement](modules/ModelCardManagement.md)
1352. [ModelCardManagement.test](modules/ModelCardManagement.test.md)
1353. [ModelCardsView.test](modules/ModelCardsView.test.md)
1354. [ModelQuotaLinks](modules/ModelQuotaLinks.md)
1355. [AgentModelAdministration](modules/AgentModelAdministration.md)
1356. [ModelQuotaLinks.test](modules/ModelQuotaLinks.test.md)
1357. [QuotaAccountAgents](modules/QuotaAccountAgents.md)
1358. [QuotaLedger](modules/QuotaLedger.md)
1359. [QuotaModelWeights](modules/QuotaModelWeights.md)
1360. [QuotaAccountPanel](modules/QuotaAccountPanel.md)
1361. [QuotaAdministration](modules/QuotaAdministration.md)
1362. [QuotaAdministration.test](modules/QuotaAdministration.test.md)
1363. [RegisterAgentDialog](modules/RegisterAgentDialog.md)
1364. [TeamConnect](modules/TeamConnect.md)
1365. [TeamProfileManager](modules/TeamProfileManager.md)
1366. [TeamDirectory](modules/TeamDirectory.md)
1367. [TeamProfileManager.test](modules/TeamProfileManager.test.md)
1368. [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md)
1369. [routingCheck](modules/routingCheck.md)
1370. [RoutingCheckNotice](modules/RoutingCheckNotice.md)
1371. [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md)
1372. [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md)
1373. [TaskBulkReassign.test](modules/TaskBulkReassign.test.md)
1374. [TaskReassign](modules/TaskReassign.md)
1375. [TaskReassign.capability.test](modules/TaskReassign.capability.test.md)
1376. [TaskRoutingSummary](modules/TaskRoutingSummary.md)
1377. [TaskSelectionBar](modules/TaskSelectionBar.md)
1378. [TaskModelPicker](modules/TaskModelPicker.md)
1379. [TaskModelPicker.test](modules/TaskModelPicker.test.md)
1380. [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md)
1381. [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md)
1382. [ContextHelp](modules/ContextHelp.md)
1383. [AppTopNav](modules/AppTopNav.md)
1384. [AppTopNav.test](modules/AppTopNav.test.md)
1385. [ContextHelp.test](modules/ContextHelp.test.md)
1386. [shellViewport.test](modules/shellViewport.test.md)
1387. [AccountMenu.test](modules/AccountMenu.test.md)
1388. [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md)
1389. [SettingsPage](modules/SettingsPage.md)
1390. [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md)
1391. [SettingsPage.labels.test](modules/SettingsPage.labels.test.md)
1392. [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md)
1393. [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md)
1394. [taskFilterDefaults](modules/taskFilterDefaults.md)
1395. [TaskFiltersBar](modules/TaskFiltersBar.md)
1396. [TaskFiltersBar.test](modules/TaskFiltersBar.test.md)
1397. [taskViewParams](modules/taskViewParams.md)
1398. [taskViewParams.test](modules/taskViewParams.test.md)
1399. [taskViewState](modules/taskViewState.md)
1400. [savedViewState](modules/savedViewState.md)
1401. [useSavedViewManager](modules/useSavedViewManager.md)
1402. [savedViewState.test](modules/savedViewState.test.md)
1403. [taskFilters](modules/taskFilters.md)
1404. [taskFilters.test](modules/taskFilters.test.md)
1405. [taskState](modules/taskState.md)
1406. [ReleaseForm](modules/ReleaseForm.md)
1407. [KanbanStoppedLane](modules/KanbanStoppedLane.md)
1408. [PagedTaskBrowser](modules/PagedTaskBrowser.md)
1409. [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md)
1410. [StatusChangeControl](modules/StatusChangeControl.md)
1411. [TaskSupersedeForm](modules/TaskSupersedeForm.md)
1412. [TaskWorkPanel](modules/TaskWorkPanel.md)
1413. [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md)
1414. [TaskPostponement.test](modules/TaskPostponement.test.md)
1415. [TaskReadView](modules/TaskReadView.md)
1416. [TaskReadView.brief.test](modules/TaskReadView.brief.test.md)
1417. [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md)
1418. [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md)
1419. [TaskReadView.test](modules/TaskReadView.test.md)
1420. [TaskReassign.test](modules/TaskReassign.test.md)
1421. [TaskRecordAcceptance.test](modules/TaskRecordAcceptance.test.md)
1422. [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md)
1423. [TaskWorkPanel.test](modules/TaskWorkPanel.test.md)
1424. [taskSearchResults](modules/taskSearchResults.md)
1425. [CommandMenu](modules/CommandMenu.md)
1426. [AppShell](modules/AppShell.md)
1427. [App](modules/App.md)
1428. [App.legacyRoutes.test](modules/App.legacyRoutes.test.md)
1429. [AppShell.test](modules/AppShell.test.md)
1430. [CommandMenu.test](modules/CommandMenu.test.md)
1431. [identityBanners.test](modules/identityBanners.test.md)
1432. [taskStateChip](modules/taskStateChip.md)
1433. [PlanAgentDefinitionSection](modules/PlanAgentDefinitionSection.md)
1434. [DefinitionReasonsChip](modules/DefinitionReasonsChip.md)
1435. [taskRowParts](modules/taskRowParts.md)
1436. [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md)
1437. [DefinitionReasonsChip.test](modules/DefinitionReasonsChip.test.md)
1438. [KanbanCard](modules/KanbanCard.md)
1439. [KanbanColumn](modules/KanbanColumn.md)
1440. [KanbanColumn.test](modules/KanbanColumn.test.md)
1441. [TaskRow](modules/TaskRow.md)
1442. [StoppedWork.test](modules/StoppedWork.test.md)
1443. [TaskRow.test](modules/TaskRow.test.md)
1444. [src_main](modules/src_main.md)
1445. [SettingsPage.test](modules/SettingsPage.test.md)
1446. [accessibilityInvariants.test](modules/accessibilityInvariants.test.md)
1447. [teamMemberLabels](modules/teamMemberLabels.md)
1448. [InitiativeForm](modules/InitiativeForm.md)
1449. [InitiativeGroupHeader](modules/InitiativeGroupHeader.md)
1450. [RoadmapView](modules/RoadmapView.md)
1451. [RoadmapView.test](modules/RoadmapView.test.md)
1452. [sampleProject.test](modules/sampleProject.test.md)
1453. [templateDefaults](modules/templateDefaults.md)
1454. [ProjectForm](modules/ProjectForm.md)
1455. [ProjectForm.test](modules/ProjectForm.test.md)
1456. [TaskForm](modules/TaskForm.md)
1457. [AssigneePicker.test](modules/AssigneePicker.test.md)
1458. [GuardedTaskDrawer](modules/GuardedTaskDrawer.md)
1459. [BacklogPanel](modules/BacklogPanel.md)
1460. [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md)
1461. [TaskEditorDrawer](modules/TaskEditorDrawer.md)
1462. [TaskEditDrawer](modules/TaskEditDrawer.md)
1463. [GanttChart](modules/GanttChart.md)
1464. [GanttChart.test](modules/GanttChart.test.md)
1465. [TaskEditDrawer.test](modules/TaskEditDrawer.test.md)
1466. [ProjectTaskTree](modules/ProjectTaskTree.md)
1467. [ProjectTasksTab](modules/ProjectTasksTab.md)
1468. [ProjectTaskTree.test](modules/ProjectTaskTree.test.md)
1469. [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md)
1470. [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md)
1471. [TaskForm.focusField.test](modules/TaskForm.focusField.test.md)
1472. [TaskForm.test](modules/TaskForm.test.md)
1473. [TaskFormSections.test](modules/TaskFormSections.test.md)
1474. [assigneeDisplay.test](modules/assigneeDisplay.test.md)
1475. [TeamReview](modules/TeamReview.md)
1476. [OperatingTeams](modules/OperatingTeams.md)
1477. [OperatingTeams.test](modules/OperatingTeams.test.md)
1478. [CreateTriageDrawer](modules/CreateTriageDrawer.md)
1479. [GanttPage](modules/GanttPage.md)
1480. [GanttPage.test](modules/GanttPage.test.md)
1481. [MyWorkPage](modules/MyWorkPage.md)
1482. [MyWorkPage.test](modules/MyWorkPage.test.md)
1483. [TeamPage](modules/TeamPage.md)
1484. [AgentModelAdministration.test](modules/AgentModelAdministration.test.md)
1485. [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md)
1486. [TeamPage.test](modules/TeamPage.test.md)
1487. [TeamPage.transport.test](modules/TeamPage.transport.test.md)
1488. [TriagePage](modules/TriagePage.md)
1489. [TriagePage.test](modules/TriagePage.test.md)
1490. [ganttChrome.test](modules/ganttChrome.test.md)
1491. [visibleWork](modules/visibleWork.md)
1492. [KanbanBoard](modules/KanbanBoard.md)
1493. [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md)
1494. [KanbanBoard.test](modules/KanbanBoard.test.md)
1495. [TaskList](modules/TaskList.md)
1496. [TaskList.test](modules/TaskList.test.md)
1497. [overviewSignals](modules/overviewSignals.md)
1498. [overviewSignals.test](modules/overviewSignals.test.md)
1499. [TasksPage](modules/TasksPage.md)
1500. [backlogScope.test](modules/backlogScope.test.md)
1501. [TasksPage.board.test](modules/TasksPage.board.test.md)
1502. [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md)
1503. [TasksPage.test](modules/TasksPage.test.md)
1504. [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md)
1505. [visibleWork.test](modules/visibleWork.test.md)
1506. [workNumbers](modules/workNumbers.md)
1507. [OnTrackSummary](modules/OnTrackSummary.md)
1508. [StatusDistribution](modules/StatusDistribution.md)
1509. [IterationOutlook.test](modules/IterationOutlook.test.md)
1510. [QuotaTargetEditor](modules/QuotaTargetEditor.md)
1511. [CapacityTable](modules/CapacityTable.md)
1512. [QuotaUtilizationPanel](modules/QuotaUtilizationPanel.md)
1513. [TeamList](modules/TeamList.md)
1514. [CapacitySection](modules/CapacitySection.md)
1515. [CapacitySection.test](modules/CapacitySection.test.md)
1516. [QuotaCapacity.test](modules/QuotaCapacity.test.md)
1517. [IterationCapacityLine](modules/IterationCapacityLine.md)
1518. [TeamList.test](modules/TeamList.test.md)
1519. [IterationList](modules/IterationList.md)
1520. [AllIterationsDrawer](modules/AllIterationsDrawer.md)
1521. [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md)
1522. [PlanBlockersSection](modules/PlanBlockersSection.md)
1523. [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md)
1524. [PlanIterationDrawers](modules/PlanIterationDrawers.md)
1525. [PlanScheduleSection](modules/PlanScheduleSection.md)
1526. [PlanWorkSection](modules/PlanWorkSection.md)
1527. [projectDetailShared](modules/projectDetailShared.md)
1528. [MilestoneFormDrawer](modules/MilestoneFormDrawer.md)
1529. [MilestonesSection](modules/MilestonesSection.md)
1530. [PostUpdateDrawer](modules/PostUpdateDrawer.md)
1531. [ProjectHeaderFields](modules/ProjectHeaderFields.md)
1532. [ProjectReleasesTab](modules/ProjectReleasesTab.md)
1533. [ProjectReleasesTab.test](modules/ProjectReleasesTab.test.md)
1534. [ProjectSummaryTab](modules/ProjectSummaryTab.md)
1535. [ProjectUpdatesTab](modules/ProjectUpdatesTab.md)
1536. [WorkMetricsLine](modules/WorkMetricsLine.md)
1537. [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md)
1538. [MetricCount.test](modules/MetricCount.test.md)
1539. [planningLinks.test](modules/planningLinks.test.md)
1540. [AnalyticsPage](modules/AnalyticsPage.md)
1541. [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md)
1542. [scopedPages.test](modules/scopedPages.test.md)
1543. [AnalyticsPage.test](modules/AnalyticsPage.test.md)
1544. [OverviewPage](modules/OverviewPage.md)
1545. [GetStartedPanel.test](modules/GetStartedPanel.test.md)
1546. [OverviewPage.test](modules/OverviewPage.test.md)
1547. [PlanPage](modules/PlanPage.md)
1548. [planProgressPlacement.test](modules/planProgressPlacement.test.md)
1549. [GetStartedFlow.test](modules/GetStartedFlow.test.md)
1550. [PlanIterations.test](modules/PlanIterations.test.md)
1551. [PlanPage.test](modules/PlanPage.test.md)
1552. [ProjectDetailPage](modules/ProjectDetailPage.md)
1553. [ProjectDetailPage.test](modules/ProjectDetailPage.test.md)
1554. [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md)
1555. [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md)
1556. [ProjectsPage](modules/ProjectsPage.md)
1557. [ProjectsPage.test](modules/ProjectsPage.test.md)
1558. [destinationEmptyStates.test](modules/destinationEmptyStates.test.md)
1559. [vite.config](modules/vite.config.md)
1560. [vitest.config](modules/vitest.config.md)
1561. [create_agent_actor](modules/create_agent_actor.md)
1562. [generate_workchord_keys](modules/generate_workchord_keys.md)
1563. [pm_harness](modules/pm_harness.md)
1564. [setup_agent_team](modules/setup_agent_team.md)
1565. [build_agent_skills](modules/build_agent_skills.md)
1566. [build_frontend_image_identity](modules/build_frontend_image_identity.md)
1567. [android_qualification](modules/android_qualification.md)
1568. [android_web_peer](modules/android_web_peer.md)
1569. [apt_runtime](modules/apt_runtime.md)
1570. [browser_performance](modules/browser_performance.md)
1571. [browser_planning_inputs](modules/browser_planning_inputs.md)
1572. [browser_worker](modules/browser_worker.md)
1573. [browser_managed_work](modules/browser_managed_work.md)
1574. [browser_write_readback](modules/browser_write_readback.md)
1575. [check_markdown_links](modules/check_markdown_links.md)
1576. [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md)
1577. [check_postgresql_documentation](modules/check_postgresql_documentation.md)
1578. [ci_runtime](modules/ci_runtime.md)
1579. [classify_change_scope](modules/classify_change_scope.md)
1580. [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md)
1581. [postgres_runtime](modules/postgres_runtime.md)
1582. [qualify_iteration_job](modules/qualify_iteration_job.md)
1583. [run_android_checks](modules/run_android_checks.md)
1584. [run_disposable_checks](modules/run_disposable_checks.md)
1585. [select_backend_tests](modules/select_backend_tests.md)
1586. [serve_disposable_api](modules/serve_disposable_api.md)
1587. [serve_disposable_oidc](modules/serve_disposable_oidc.md)
1588. [test_apt_runtime](modules/test_apt_runtime.md)
1589. [test_check_markdown_links](modules/test_check_markdown_links.md)
1590. [test_ci_runtime](modules/test_ci_runtime.md)
1591. [test_classify_change_scope](modules/test_classify_change_scope.md)
1592. [test_database_shards](modules/test_database_shards.md)
1593. [test_frontend_outside_reads](modules/test_frontend_outside_reads.md)
1594. [test_native_runtimes](modules/test_native_runtimes.md)
1595. [test_select_backend_tests](modules/test_select_backend_tests.md)
1596. [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md)
1597. [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md)
1598. [start_demo_workspace](modules/start_demo_workspace.md)
1599. [generate_agent_team_contract](modules/generate_agent_team_contract.md)
1600. [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md)
1601. [generate_client_contract](modules/generate_client_contract.md)
1602. [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md)
1603. [load_common](modules/load_common.md)
1604. [collect](modules/collect.md)
1605. [result](modules/result.md)
1606. [compare](modules/compare.md)
1607. [finalize](modules/finalize.md)
1608. [qualify](modules/qualify.md)
1609. [resilience](modules/resilience.md)
1610. [run](modules/run.md)
1611. [seal](modules/seal.md)
1612. [seed](modules/seed.md)
1613. [source_binding](modules/source_binding.md)
1614. [local_baseline](modules/local_baseline.md)
1615. [service_worksets](modules/service_worksets.md)
1616. [explorer_cards](modules/explorer_cards.md)
1617. [export_acceptance_artifacts](modules/export_acceptance_artifacts.md)
1618. [isolated_rehearsal](modules/isolated_rehearsal.md)
1619. [record_release_deployment](modules/record_release_deployment.md)
1620. [seed_adoption_env](modules/seed_adoption_env.md)
1621. [write_deployment_record](modules/write_deployment_record.md)

## Module-level side effects

| Module | Import-time calls |
|--------|-------------------|
| [admin_read](modules/admin_read.md) | `ADMIN_READ_ROUTES = frozenset`, `_SECRET_NAME_PARTS = frozenset` |
| [app_authority](modules/app_authority.md) | `AGENT_PROTOCOL_SOURCES = frozenset`, `_SUPPLIER_MEASUREMENT = ProjectlessWrite`, `WORKSPACE_READ_TABLES = frozenset`, `SHARED_READ_TABLES = frozenset` |
| [acceptance_artifacts](modules/acceptance_artifacts.md) | `RECEIPT_NAME = re.compile`, `PUBLIC_PIN_NAME = re.compile` |
| [build_identity](modules/build_identity.md) | `BUILD_IDENTITY_PATH = Path` |
| [demo_workspace](modules/demo_workspace.md) | `DELIVERY_SHA = hashlib.sha1(b'demo-workspace-delivery').hexdigest` |
| [iteration_release](modules/iteration_release.md) | `SHA = re.compile`, `ENVIRONMENT_NAME = re.compile`, `DEPLOYMENT_ENVIRONMENT = re.compile`, `REMOTE_NAME = re.compile` |
| [iteration_review](modules/iteration_review.md) | `SERVER_APPROVAL_FEATURES = frozenset` |
| [app_database](modules/app_database.md) | `settings = get_settings`, `database_configuration = parse_database_configuration`, `engine = create_async_engine`, `install_database_instrumentation`, `async_session_maker = async_sessionmaker`, `_EXPLAIN_SCHEDULE_PATH = re.compile` |
| [database_config](modules/database_config.md) | `_POSTGRESQL_CONNECTION_QUERY_KEYS = frozenset`, `_APPLICATION_NAME_PATTERN = re.compile`, `_POSTGRESQL_ROLE_PATTERN = re.compile` |
| [catalog](modules/catalog.md) | `TARGET_OWNED_TABLES = frozenset`, `TEXT_JSON_COLUMNS = frozenset` |
| [database_migration_closeout](modules/database_migration_closeout.md) | `POSTGRESQL_VERSION_PATTERN = re.compile`, `SAFE_IDENTIFIER_PATTERN = re.compile`, `APPLICATION_VERSION_PATTERN = re.compile`, `RELEASE_GATE_IDS = tuple`, `NON_WAIVABLE_TASKS = frozenset`, `NON_WAIVABLE_GATES = frozenset` |
| [database_migration_cutover](modules/database_migration_cutover.md) | `SHA256_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `IMAGE_PATTERN = re.compile`, `GATE_IDS = tuple`, `OPERATOR_ROLES = frozenset`, `DOCUMENTATION_CHECKS = frozenset`, `QUALIFICATION_GATES = frozenset` |
| [source](modules/source.md) | `DRAIN_EVIDENCE_MAX_AGE = timedelta` |
| [transfer](modules/transfer.md) | `MIGRATION_LOADER_LOCK_NAMESPACE = int.from_bytes`, `REPAIR_OWNED_TABLES = frozenset` |
| [database_runtime](modules/database_runtime.md) | `logger = logging.getLogger`, `T = TypeVar`, `RETRYABLE_TRANSACTION_SQLSTATES = frozenset`, `RETRYABLE_CONNECTION_SQLSTATES = frozenset` |
| [http_authority](modules/http_authority.md) | `_STEP_UP_PATTERNS = tuple` |
| [app_main](modules/app_main.md) | `settings = get_settings`, `app = FastAPI`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.add_middleware`, `app.add_middleware`, `app.add_middleware`, `app.add_middleware`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `mount_mcp_http` |
| [app_maintenance](modules/app_maintenance.md) | `SAFE_HTTP_METHODS = frozenset`, `_CORRELATION_ID_PATTERN = re.compile` |
| [mcp_agent_tools](modules/mcp_agent_tools.md) | `_AGENT_ASSIGNMENT_CREATE_ADAPTER = TypeAdapter`, `_AGENT_ASSIGNMENT_UPDATE_ADAPTER = TypeAdapter`, `_AGENT_WORK_BEGIN_ADAPTER = TypeAdapter` |
| [mcp_server](modules/mcp_server.md) | `_http_agent_key = ContextVar`, `READ_ONLY_TOOL = ToolAnnotations`, `WRITE_TOOL = ToolAnnotations`, `REMOVAL_TOOL = ToolAnnotations`, `mcp = create_mcp_server` |
| [migrations_env](modules/migrations_env.md) | `settings = get_settings`, `database_configuration = parse_database_configuration`, `config.set_main_option`, `fileConfig`, `run_migrations_offline`, `run_migrations_online` |
| [models_agent](modules/models_agent.md) | `TeamMemberProfile.agent_connected = column_property` |
| [models_calendar](modules/models_calendar.md) | `iteration_annual_calendars = Table`, `profile_annual_calendars = Table` |
| [delivery_observation](modules/delivery_observation.md) | `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen` |
| [models_execution_usage](modules/models_execution_usage.md) | `event.listen`, `event.listen` |
| [models_project](modules/models_project.md) | `_inherited = select(_parent.c.team_id).where(_parent.c.id == _project.c.initiative_id).correlate(_project).scalar_subquery`, `_effective = func.coalesce`, `Project.effective_team_id = column_property`, `Project._initiative_version = column_property`, `Project._roster_version = column_property` |
| [recovery](modules/recovery.md) | `event.listen` |
| [models_release](modules/models_release.md) | `release_tasks = Table` |
| [models_runtime_observation](modules/models_runtime_observation.md) | `event.listen` |
| [models_supplier_quota](modules/models_supplier_quota.md) | `AMOUNT_SCALE = Decimal`, `event.listen`, `event.listen`, `SUPPLIER_QUOTA_TABLES = frozenset` |
| [models_task_replacement](modules/models_task_replacement.md) | `Task.successor_task_id = column_property`, `Task.successor_kind = column_property` |
| [team_member](modules/team_member.md) | `TeamMember.assignee_kind = column_property` |
| [observability](modules/observability.md) | `logger = logging.getLogger` |
| [app_project_access](modules/app_project_access.md) | `EXPLAINED_STATUSES = frozenset` |
| [refusal_next_steps](modules/refusal_next_steps.md) | `_RECORD_PROVENANCE = _step`, `_ASSIGN_INDEPENDENT_VERIFIER = _step`, `_READY_TEAM_ACTOR = _step`, `NOT_REFUSAL_CODES = frozenset` |
| [routers_agent](modules/routers_agent.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [agent_catalog](modules/agent_catalog.md) | `router = APIRouter`, `OPERATOR_ATTESTATION = Depends` |
| [routers_agent_connect](modules/routers_agent_connect.md) | `router = APIRouter` |
| [routers_agent_planning](modules/routers_agent_planning.md) | `router = APIRouter` |
| [agent_skill_bundles](modules/agent_skill_bundles.md) | `router = APIRouter`, `well_known_router = APIRouter` |
| [calendars](modules/calendars.md) | `router = APIRouter` |
| [routers_capacity](modules/routers_capacity.md) | `router = APIRouter` |
| [delivery_dependencies](modules/delivery_dependencies.md) | `router = APIRouter` |
| [routers_discussion](modules/routers_discussion.md) | `router = APIRouter` |
| [routers_email_settings](modules/routers_email_settings.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [export](modules/export.md) | `router = APIRouter` |
| [routers_gantt](modules/routers_gantt.md) | `router = APIRouter` |
| [routers_github](modules/routers_github.md) | `router = APIRouter` |
| [routers_identity](modules/routers_identity.md) | `router = APIRouter`, `WORKSPACE_ADMIN_ROLES = frozenset`, `PROJECT_ROLES = frozenset` |
| [routers_intake](modules/routers_intake.md) | `router = APIRouter` |
| [iterations](modules/iterations.md) | `router = APIRouter` |
| [labels](modules/labels.md) | `router = APIRouter` |
| [routers_llm](modules/routers_llm.md) | `router = APIRouter` |
| [maintenance_windows](modules/maintenance_windows.md) | `router = APIRouter` |
| [routers_operating_teams](modules/routers_operating_teams.md) | `router = APIRouter` |
| [outbound_webhooks](modules/outbound_webhooks.md) | `router = APIRouter` |
| [plan_shares](modules/plan_shares.md) | `router = APIRouter` |
| [projects](modules/projects.md) | `router = APIRouter` |
| [request_sources](modules/request_sources.md) | `router = APIRouter` |
| [saved_views](modules/saved_views.md) | `router = APIRouter` |
| [routers_scheduling_rules](modules/routers_scheduling_rules.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [routers_session](modules/routers_session.md) | `router = APIRouter` |
| [snapshots](modules/snapshots.md) | `router = APIRouter` |
| [supplier_accounts](modules/supplier_accounts.md) | `router = APIRouter`, `Admin = Depends` |
| [routers_system_settings](modules/routers_system_settings.md) | `router = APIRouter` |
| [routers_task_domain](modules/routers_task_domain.md) | `router = APIRouter` |
| [tasks](modules/tasks.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [routers_team](modules/routers_team.md) | `router = APIRouter`, `router.include_router` |
| [templates](modules/templates.md) | `router = APIRouter` |
| [time_entries](modules/time_entries.md) | `router = APIRouter` |
| [routers_triage](modules/routers_triage.md) | `router = APIRouter` |
| [runtime_telemetry](modules/runtime_telemetry.md) | `worker_operation = ContextVar`, `metrics = MetricRegistry`, `activity = RuntimeActivity`, `correlation_id_context = ContextVar` |
| [schemas_agent](modules/schemas_agent.md) | `SUPPORTED_AGENT_SCOPES = frozenset`, `HARNESS_KIND_PATTERN = re.compile` |
| [agent_routing](modules/agent_routing.md) | `MAX_REASON_CODES = len` |
| [agent_team_setup](modules/agent_team_setup.md) | `_BINDING_KEY_RE = re.compile`, `AGENT_TEAM_ROLE_RULE_FIELDS = frozenset`, `SECRET_QUERY_KEYS = frozenset` |
| [schemas_gantt](modules/schemas_gantt.md) | `GanttTask.model_rebuild` |
| [schemas_model_card](modules/schemas_model_card.md) | `_NOT_NULL_ON_UPDATE = frozenset` |
| [schemas_network_access](modules/schemas_network_access.md) | `FINGERPRINT_PATTERN = re.compile` |
| [schemas_release](modules/schemas_release.md) | `DEPLOYMENT_CLOCK_SKEW = timedelta` |
| [schemas_supplier_quota](modules/schemas_supplier_quota.md) | `SupplierAccountResponse.model_rebuild`, `SupplierMeasurementResponse.model_rebuild` |
| [schemas_task](modules/schemas_task.md) | `TaskResponse.model_rebuild` |
| [admin_elevation](modules/admin_elevation.md) | `FAILURE_WINDOW = timedelta`, `LOCAL_CODE_LIFETIME = timedelta`, `WORKSPACE_ADMIN_ROLES = frozenset` |
| [admin_key_usage](modules/admin_key_usage.md) | `ADMIN_KEY_USE_WRITE_INTERVAL = timedelta` |
| [agent_dispatchability](modules/agent_dispatchability.md) | `ANY_TEAM = DispatchTeam` |
| [agent_readiness](modules/agent_readiness.md) | `DEFAULT_AGENT_CAPABILITY_SLUGS = frozenset`, `DEFINITION_CRITERION_KEYS = frozenset`, `DESCRIPTION_SIGNAL_PATTERN = re.compile`, `BULLET_PATTERN = re.compile` |
| [agent_routing_observability](modules/agent_routing_observability.md) | `MAX_ROUTING_OPERATIONAL_EXCLUSIONS = min`, `_COMMON_FIELDS = frozenset`, `_INTEGER_FIELDS = frozenset`, `_BOOLEAN_FIELDS = frozenset`, `_DIGEST_FIELDS = frozenset`, `_CODE_LIST_FIELDS = frozenset`, `_EXCLUSION_FIELDS = frozenset` |
| [agent_routing_policy](modules/agent_routing_policy.md) | `MODEL_FAILURE_CATEGORIES = frozenset`, `SERVER_OWNED_ROUTING_SNAPSHOT_SCHEMAS = frozenset`, `CONTEXT_TIER_ORDER = MappingProxyType`, `EFFORT_ORDER = MappingProxyType`, `COST_TIER_ORDER = MappingProxyType`, `LATENCY_TIER_ORDER = MappingProxyType`, `DIFFICULTY_BAND_ORDER = MappingProxyType`, `REVIEW_MODE_ORDER = MappingProxyType`, `ROUTING_SKILL_KEYS = frozenset`, `CAPABILITY_LABEL_SKILL_KEYS = MappingProxyType`, `REASON_CODE_RULES = MappingProxyType`, `ASSESSMENT_REASON_CODES = frozenset`, `VALID_ASSIGNMENT_INTENTS = MappingProxyType`, `EXECUTION_ROLES = frozenset`, `VERIFICATION_ROLES = frozenset`, `ROLE_PROFILE_ASSIGNMENT_MODES = MappingProxyType` |
| [agent_routing_rollout](modules/agent_routing_rollout.md) | `_BLOCKER_CODE_PATTERN = re.compile`, `_TOPOLOGY_ID_PATTERN = re.compile`, `_topology_readiness_context = ContextVar` |
| [agent_service](modules/agent_service.md) | `ALL_AGENT_SCOPES = sorted` |
| [agent_skill_bundle_service](modules/agent_skill_bundle_service.md) | `logger = logging.getLogger` |
| [agent_team_setup_service](modules/agent_team_setup_service.md) | `EXTRA_SCOPE_OPERATIONS = frozenset`, `TEAM_SETTINGS_FIELDS = frozenset`, `CALLER_PRESENCE_BLOCKERS = frozenset` |
| [agent_work_service](modules/agent_work_service.md) | `logger = logging.getLogger` |
| [assignee_recommendation_service](modules/assignee_recommendation_service.md) | `TOKEN_PATTERN = re.compile` |
| [email_settings_service](modules/email_settings_service.md) | `logger = logging.getLogger` |
| [execution_planning_window](modules/execution_planning_window.md) | `PLANNING_ONLY_FIELDS = frozenset` |
| [github_status_service](modules/github_status_service.md) | `logger = logging.getLogger` |
| [identity_service](modules/identity_service.md) | `LOGIN_ATTEMPT_LIFETIME = timedelta` |
| [import_review_service](modules/import_review_service.md) | `_DIGEST_PATTERN = re.compile` |
| [language_service](modules/language_service.md) | `_CYRILLIC_RE = re.compile`, `_LATIN_RE = re.compile`, `logger = logging.getLogger`, `SUPPLIER_QUOTA_ISSUE_CODES = frozenset` |
| [llm_service](modules/llm_service.md) | `logger = logging.getLogger`, `_BEARER = re.compile` |
| [maintenance_window_service](modules/maintenance_window_service.md) | `MAX_WINDOW = timedelta` |
| [merge_approval_service](modules/merge_approval_service.md) | `logger = logging.getLogger` |
| [services_network_access](modules/services_network_access.md) | `_SHARED_ADDRESS_SPACE = ipaddress.ip_network`, `_UNIQUE_LOCAL = ipaddress.ip_network` |
| [notification_service](modules/notification_service.md) | `logger = logging.getLogger` |
| [outbound_webhook_service](modules/outbound_webhook_service.md) | `logger = logging.getLogger` |
| [pipeline_filters](modules/pipeline_filters.md) | `_CHILD_IGNORED_FILTERS = dict.fromkeys` |
| [pipeline_read_service](modules/pipeline_read_service.md) | `STAGES = get_args` |
| [plan_checkpoints](modules/plan_checkpoints.md) | `REPORTED_TEAM_CODES = frozenset` |
| [planning_window_reconciliation](modules/planning_window_reconciliation.md) | `_EVIDENCE_DIGEST = re.compile`, `_SNAPSHOT_CACHE = OrderedDict`, `_CACHE_LOCK = Lock` |
| [pm_harness_service](modules/pm_harness_service.md) | `GRANT_LIFETIME = timedelta`, `SESSION_LIFETIME = timedelta` |
| [project_github_repository_service](modules/project_github_repository_service.md) | `_REPOSITORY = re.compile` |
| [quota_planning](modules/quota_planning.md) | `ADVISORY_ISSUE_CODES = frozenset`, `HUNDRED = Decimal`, `EPSILON = Decimal`, `NOON = time` |
| [routing_calibration_contract_service](modules/routing_calibration_contract_service.md) | `_REVIEW_CLOCK_SKEW = timedelta` |
| [scheduler_service](modules/scheduler_service.md) | `logger = logging.getLogger` |
| [scheduling_rules_service](modules/scheduling_rules_service.md) | `logger = logging.getLogger`, `CONDITION_PATTERN = re.compile` |
| [session_service](modules/session_service.md) | `_SESSION_TOKEN_PATTERN = re.compile`, `logger = logging.getLogger`, `_untrusted_proxy_seen = threading.Event`, `_untrusted_proxy_lock = threading.Lock` |
| [snapshot_service](modules/snapshot_service.md) | `SNAPSHOTS_DIR = Path`, `SNAPSHOT_REASON_PATTERN = re.compile`, `SNAPSHOT_FILENAME_PATTERN = re.compile` |
| [supplier_capacity_service](modules/supplier_capacity_service.md) | `MAX_EXPECTED_HOURS = Decimal`, `MIN_SAMPLE_HOURS = Decimal`, `HOUR = Decimal` |
| [supplier_quota_service](modules/supplier_quota_service.md) | `WEEK = timedelta`, `STALE_AFTER = timedelta`, `EARLY_RESET = timedelta`, `MAX_RESET_AHEAD = timedelta`, `MAX_SESSION_LIMIT_AHEAD = timedelta`, `CLOCK_SKEW = timedelta`, `HUNDRED = Decimal`, `ZERO = Decimal` |
| [supplier_run_service](modules/supplier_run_service.md) | `MEASUREMENT_GRACE = timedelta`, `REPORT_WAIT = timedelta`, `MIN_SAMPLE_HOURS = Decimal`, `MAX_CHARGE = Decimal`, `MILLION = Decimal`, `CACHE_WRITE_FACTOR = Decimal`, `RECENT_FLAGS = timedelta` |
| [system_settings_service](modules/system_settings_service.md) | `logger = logging.getLogger`, `LEGACY_EMAIL_SETTINGS_FILE = Path` |
| [task_display_state](modules/task_display_state.md) | `STORED_STATES = tuple` |
| [task_reactivation_service](modules/task_reactivation_service.md) | `logger = logging.getLogger` |
| [task_replacement_service](modules/task_replacement_service.md) | `logger = logging.getLogger` |
| [task_routing_service](modules/task_routing_service.md) | `_TEXT_ROUTING = re.compile`, `_FIRST_SENTENCE = re.compile`, `_INLINE = re.compile`, `_MOVES = re.compile`, `_REVIEWER = re.compile`, `_INDEPENDENT = re.compile` |
| [web_intake_service](modules/web_intake_service.md) | `default_web_intake_rate_limiter = WebIntakeRateLimiter` |
| [settings_read](modules/settings_read.md) | `READABLE_SETTINGS_PATHS = frozenset` |
| [command_reason](modules/command_reason.md) | `_UNPRINTABLE = re.compile`, `_ENCODED_VALUE = re.compile` |
| [github_links](modules/github_links.md) | `_FULL_COMMIT_SHA = re.compile` |
| [text_similarity](modules/text_similarity.md) | `TOKEN_PATTERN = re.compile` |
| [test_autonomy_foundation](modules/test_autonomy_foundation.md) | `NOW = datetime` |
| [test_server_acceptance](modules/test_server_acceptance.md) | `NOW = datetime.now(UTC).replace`, `PRIVATE_KEY = Ed25519PrivateKey.from_private_bytes`, `PUBLIC_KEY_BYTES = PRIVATE_KEY.public_key().public_bytes`, `PUBLIC_KEY_BASE64 = base64.b64encode(PUBLIC_KEY_BYTES).decode` |
| [test_work_package_service](modules/test_work_package_service.md) | `DIGESTS = tuple` |
| [conftest](modules/conftest.md) | `os.environ.setdefault` |
| [postgresql_migrations_env](modules/postgresql_migrations_env.md) | `run_migrations_offline`, `run_migrations_online` |
| [test_admin_key_usage_migration](modules/test_admin_key_usage_migration.md) | `MIGRATION = importlib.import_module` |
| [test_admin_step_up_migration](modules/test_admin_step_up_migration.md) | `MIGRATION = importlib.import_module` |
| [test_catalog_effort_migration](modules/test_catalog_effort_migration.md) | `_CATALOG_ROW = text` |
| [test_migration_chain_order](modules/test_migration_chain_order.md) | `_FILE_NUMBER = re.compile`, `LEGACY_OUT_OF_ORDER = frozenset` |
| [test_model_cards_migration](modules/test_model_cards_migration.md) | `_CARD = text` |
| [test_person_merge_approval_migration](modules/test_person_merge_approval_migration.md) | `MIGRATION = importlib.import_module` |
| [test_populated_history_migration](modules/test_populated_history_migration.md) | `PROJECTS_CREATED = datetime` |
| [test_profile_merge_tombstone_migration](modules/test_profile_merge_tombstone_migration.md) | `MIGRATION = importlib.import_module` |
| [test_project_github_repositories_migration](modules/test_project_github_repositories_migration.md) | `MIGRATION = importlib.import_module` |
| [test_release_move_archive_migration](modules/test_release_move_archive_migration.md) | `MIGRATION = importlib.import_module` |
| [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md) | `_CONTRACT_ROW = text` |
| [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md) | `_CATALOG_ROW = text`, `_KEY_ROW = text` |
| [test_run_harness_session_migration](modules/test_run_harness_session_migration.md) | `MIGRATION = importlib.import_module` |
| [test_task_approvals_migration](modules/test_task_approvals_migration.md) | `MIGRATION = importlib.import_module` |
| [test_task_postponement_migration](modules/test_task_postponement_migration.md) | `AT = datetime` |
| [test_task_supersession_migration](modules/test_task_supersession_migration.md) | `MIGRATION = importlib.import_module` |
| [test_workspace_admin_grant_migration](modules/test_workspace_admin_grant_migration.md) | `MIGRATION = importlib.import_module` |
| [test_android_cleanup](modules/test_android_cleanup.md) | `sys.path.insert` |
| [test_load_seed_postgresql](modules/test_load_seed_postgresql.md) | `sys.path.insert` |
| [test_load_tooling](modules/test_load_tooling.md) | `sys.path.insert` |
| [test_routing_evidence](modules/test_routing_evidence.md) | `sys.path.insert` |
| [both_databases](modules/both_databases.md) | `both_databases = pytest.mark.parametrize` |
| [support_database](modules/support_database.md) | `TEST_DATABASE_PATTERN = re.compile`, `TEST_RUNTIME_ROLE_PATTERN = re.compile`, `DEFAULT_POSTGRES_HOSTS = frozenset`, `ADMIN_DATABASES = frozenset` |
| [legacy_iteration](modules/legacy_iteration.md) | `legacy_iterations = Table` |
| [routes](modules/routes.md) | `READ_METHODS = frozenset` |
| [test_admin_step_up](modules/test_admin_step_up.md) | `NON_ASCII = 'csrf-é'.encode` |
| [test_agent_admin_read](modules/test_agent_admin_read.md) | `CATALOG_PRINCIPAL_OPERATIONS = _catalog_principal_operations` |
| [test_agent_discovery_report](modules/test_agent_discovery_report.md) | `NOW = datetime.fromisoformat` |
| [test_agent_dispatchability](modules/test_agent_dispatchability.md) | `WORKER_SCOPES = json.dumps`, `PM_SCOPES = json.dumps` |
| [test_agent_key_delivery](modules/test_agent_key_delivery.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module`, `posix_only = pytest.mark.skipif` |
| [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module` |
| [test_agent_routing_service](modules/test_agent_routing_service.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md) | `pytestmark = pytest.mark.usefixtures`, `_FIXED_NOW = datetime` |
| [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md) | `ROLE_GUIDES = sorted` |
| [test_agent_skill_validation_modes](modules/test_agent_skill_validation_modes.md) | `sys.path.insert` |
| [test_agent_team_manifest_codes](modules/test_agent_team_manifest_codes.md) | `CODE_SHAPE = re.compile`, `FIELD_NAMES = frozenset` |
| [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_team_runtime_identity_settle](modules/test_agent_team_runtime_identity_settle.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_team_setup](modules/test_agent_team_setup.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md) | `SPEC = importlib.util.spec_from_file_location`, `setup_agent_team = importlib.util.module_from_spec`, `SPEC.loader.exec_module` |
| [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md) | `FIXED_NOW = datetime` |
| [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_backend_lock_files](modules/test_backend_lock_files.md) | `PIN = re.compile` |
| [test_client_address_forwarding](modules/test_client_address_forwarding.md) | `needs_docker = pytest.mark.skipif` |
| [test_command_reason_header](modules/test_command_reason_header.md) | `ENCODED = encode_command_reason` |
| [test_compose_settings_coverage](modules/test_compose_settings_coverage.md) | `ALL = frozenset`, `LOCAL_STACKS = frozenset`, `DEVELOPMENT_STACKS = frozenset`, `INTERPOLATION = re.compile`, `NAMED_VOLUME = re.compile`, `BIND_PROPAGATION = frozenset`, `SHORT_SYNTAX_ITEM = re.compile` |
| [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md) | `FIXTURE = json.loads` |
| [test_demo_workspace](modules/test_demo_workspace.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_dependency_date_cascade](modules/test_dependency_date_cascade.md) | `PLANNED_START = date`, `LATER_START = date` |
| [test_deployment_record](modules/test_deployment_record.md) | `ACCEPTANCE_SCRIPT = Path(seed.__file__).with_name` |
| [test_execution_reconciliation](modules/test_execution_reconciliation.md) | `database_engines = pytest.mark.parametrize` |
| [test_github_release_publication](modules/test_github_release_publication.md) | `PUBLISHED_AT = datetime` |
| [test_iteration_hooks](modules/test_iteration_hooks.md) | `CLI = Path(sys.executable).with_name` |
| [test_lan_gateway_configuration](modules/test_lan_gateway_configuration.md) | `TEMPLATE_VARIABLE = re.compile`, `QUERY_VARIABLES = re.compile` |
| [test_llm_service](modules/test_llm_service.md) | `TEMPERATURE_REFUSED = refusal` |
| [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md) | `needs_docker = pytest.mark.skipif` |
| [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md) | `READ_NAME = re.compile` |
| [test_native_connections](modules/test_native_connections.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode` |
| [test_observer_sessions](modules/test_observer_sessions.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode`, `OBSERVER_CAP = timedelta`, `PERSON_CAP = timedelta` |
| [test_plan_checkpoints](modules/test_plan_checkpoints.md) | `READY = dict` |
| [test_pm_harnesses_and_ownership](modules/test_pm_harnesses_and_ownership.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_projectless_agent_writes](modules/test_projectless_agent_writes.md) | `PROJECT_WRITER = frozenset` |
| [test_quota_planning](modules/test_quota_planning.md) | `NOW = datetime`, `RESETS = datetime`, `WORKER_SCOPES = json.dumps` |
| [test_release_disconnected_work](modules/test_release_disconnected_work.md) | `pytestmark = pytest.mark.usefixtures`, `STALE = timedelta` |
| [test_review_provenance](modules/test_review_provenance.md) | `database_engines = pytest.mark.parametrize` |
| [test_review_provenance_transports](modules/test_review_provenance_transports.md) | `databases = pytest.mark.parametrize` |
| [test_runner_lifecycle](modules/test_runner_lifecycle.md) | `example = _load_example`, `SUPPORTED = list`, `OLDER = sorted` |
| [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md) | `TODAY = date`, `NOW = datetime.fromisoformat` |
| [test_supplier_capacity](modules/test_supplier_capacity.md) | `H = timedelta`, `MIGRATION = importlib.import_module` |
| [test_supplier_cost_limits](modules/test_supplier_cost_limits.md) | `MIGRATION = importlib.import_module` |
| [test_supplier_quota](modules/test_supplier_quota.md) | `NOW = datetime.fromisoformat`, `RESETS = datetime.fromisoformat`, `MIGRATION = importlib.import_module` |
| [test_supplier_run_charges](modules/test_supplier_run_charges.md) | `NOW = datetime.fromisoformat`, `MIGRATION = importlib.import_module` |
| [test_task_model_choice](modules/test_task_model_choice.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_team_pm_recovery](modules/test_team_pm_recovery.md) | `DATABASES = pytest.mark.parametrize` |
| [test_team_topology_read](modules/test_team_topology_read.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_trusted_local_agent_authority](modules/test_trusted_local_agent_authority.md) | `SCOPES = frozenset`, `AGENT = Authority`, `PERSON = Authority` |
| [single-page-toolbar](modules/single-page-toolbar.md) | `CALL = Symbol`, `DYNAMIC = Symbol`, `ALL = Symbol`, `WRAPPERS = Set`, `ELEMENT_FACTORIES = Set`, `MUTATING_METHODS = Set`, `PER_ITEM_METHODS = Set`, `exportCache = Map` |
| [check-bundle-budget](modules/check-bundle-budget.md) | `BUDGETS = freeze` |
| [check-query-feedback](modules/check-query-feedback.md) | `HOOK_KINDS = Map`, `defaultBaselinePath = join` |
| [check-query-feedback.test](modules/check-query-feedback.test.md) | `describe` |
| [check-tailwind-classes](modules/check-tailwind-classes.md) | `semanticRoots = Set`, `colorUtilityPrefixes = sort`, `colorUtilitySource = join`, `semanticRootSource = join`, `semanticClassPattern = RegExp`, `legacyClassPattern = RegExp`, `rawPaletteClassPattern = RegExp`, `darkVariantClassPattern = RegExp`, `arbitraryColorClassPattern = RegExp`, `translucentSemanticTextPattern = RegExp`, `globalsCss = readFileSync`, `semanticColorNames = Set` |
| [check-task-selection-layout](modules/check-task-selection-layout.md) | `appUrl = arg`, `pagePath = arg`, `devtoolsUrl = arg`, `shotsDir = arg`, `maxFirstRow = Number`, `log` |
| [find-unread-i18n-keys](modules/find-unread-i18n-keys.md) | `srcRoot = resolve`, `resourceFiles = Set`, `sourceFiles = filesUnder`, `parsed = Map`, `importMaps = Map`, `english = get`, `englishObject = resolveObject`, `translationProperty = find`, `fullKeys = Set`, `keyLocations = Map`, `subtreeKeys = Map`, `flattenResolved`, `usedLiterals = Set`, `dynamicPrefixes = Set`, `dynamicLookups = Map`, `usedSubtrees = Set`, `relevantDynamicPrefixes = sort`, `unmatched = filter`, `sort`, `retiredUnread = filter`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log` |
| [find-unused-exports](modules/find-unused-exports.md) | `srcRoot = resolve`, `scopes = flatMap`, `sourceFiles = filesUnder`, `parsed = Map`, `exports = Map`, `imported = Map`, `selected = sort`, `log`, `log`, `log` |
| [App.legacyRoutes.test](modules/App.legacyRoutes.test.md) | `mock`, `mock`, `describe` |
| [App](modules/App.md) | `OverviewPage = lazy`, `LandingPage = lazy`, `PlanPage = lazy`, `PlanSharePage = lazy`, `TeamPage = lazy`, `TasksPage = lazy`, `MyWorkPage = lazy`, `NativeConnectionPage = lazy`, `TriagePage = lazy`, `ProjectsPage = lazy`, `ProjectDetailPage = lazy`, `ProjectReleaseDetailPage = lazy`, `GanttPage = lazy`, `AnalyticsPage = lazy`, `SettingsPage = lazy`, `NotFoundPage = lazy` |
| [UserSessionBadge.test](modules/UserSessionBadge.test.md) | `sessionServiceMock = hoisted`, `mock`, `describe` |
| [AdminLockedSurface.test](modules/AdminLockedSurface.test.md) | `mock`, `describe` |
| [AdminViewIndicator.test](modules/AdminViewIndicator.test.md) | `describe`, `describe` |
| [AgentAdminSession.test](modules/AgentAdminSession.test.md) | `mock`, `describe` |
| [adminUnlockOwnership.test](modules/adminUnlockOwnership.test.md) | `sources = glob`, `describe` |
| [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md) | `agentServiceMock = hoisted`, `mock`, `describe` |
| [AssignedAgentsSummary](modules/AssignedAgentsSummary.md) | `KNOWN_PURPOSES = Set`, `KNOWN_STATES = Set` |
| [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md) | `describe` |
| [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md) | `agentServiceMock = hoisted`, `useAgentAccessMock = hoisted`, `mock`, `mock`, `dispatchableRoster = map`, `describe`, `describe` |
| [TaskRoutingPanel](modules/TaskRoutingPanel.md) | `SKILL_CATALOG_READ_SCOPES = Set`, `TEAM_ASSIGNMENT_READ_SCOPES = Set` |
| [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md) | `metrics = hoisted`, `iterationsMock = hoisted`, `projects = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md) | `delivery = hoisted`, `mock`, `mock`, `service = hoisted`, `mock`, `describe` |
| [IterationOutlook.test](modules/IterationOutlook.test.md) | `mock`, `describe` |
| [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md) | `mock`, `beforeEach`, `describe` |
| [InteractiveCalendar.test](modules/InteractiveCalendar.test.md) | `describe`, `describe` |
| [CapacitySection.test](modules/CapacitySection.test.md) | `mock`, `mock`, `mock`, `it`, `capacityApi = hoisted`, `mock`, `mock`, `mock`, `mock`, `it`, `it`, `it` |
| [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md) | `roster = hoisted`, `mock`, `team = hoisted`, `planning = hoisted`, `mock`, `mock`, `beforeEach`, `describe` |
| [QuotaCapacity.test](modules/QuotaCapacity.test.md) | `team = hoisted`, `mock`, `iterations = hoisted`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |
| [TeamForm.test](modules/TeamForm.test.md) | `roster = hoisted`, `mock`, `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |
| [TeamList.test](modules/TeamList.test.md) | `team = hoisted`, `mock`, `iterations = hoisted`, `mock`, `describe` |
| [Button.test](modules/Button.test.md) | `describe` |
| [Button](modules/Button.md) | `Button = forwardRef` |
| [ButtonLink.test](modules/ButtonLink.test.md) | `describe`, `describe` |
| [ButtonLink](modules/ButtonLink.md) | `ButtonLink = forwardRef` |
| [Checkbox](modules/Checkbox.md) | `Checkbox = forwardRef` |
| [DisabledControl.test](modules/DisabledControl.test.md) | `describe` |
| [Input.test](modules/Input.test.md) | `describe` |
| [Input](modules/Input.md) | `Input = forwardRef` |
| [Select.test](modules/Select.test.md) | `describe` |
| [Select](modules/Select.md) | `Select = forwardRef` |
| [Textarea](modules/Textarea.md) | `Textarea = forwardRef` |
| [dialogLayer](modules/dialogLayer.md) | `focusableSelector = join` |
| [formControlLabels.test](modules/formControlLabels.test.md) | `root = resolve`, `LABEL_WRAPPERS = Set`, `it` |
| [iconButtonTooltips.test](modules/iconButtonTooltips.test.md) | `root = resolve`, `it` |
| [ToastProvider.test](modules/ToastProvider.test.md) | `describe` |
| [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md) | `afterEach`, `it`, `it`, `it` |
| [toast](modules/toast.md) | `ToastContext = createContext` |
| [GanttChart.test](modules/GanttChart.test.md) | `ganttServiceMock = hoisted`, `mock`, `mock`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md) | `t = bind` |
| [TaskEditDrawer.test](modules/TaskEditDrawer.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `it`, `it` |
| [UnscheduledTasks.test](modules/UnscheduledTasks.test.md) | `it`, `it`, `it`, `it` |
| [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `planningMock = hoisted`, `exportMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [IterationForm.test](modules/IterationForm.test.md) | `planningMock = hoisted`, `mock`, `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `calendarServiceMock = hoisted`, `iterationStoreMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [iterationImportMapping.test](modules/iterationImportMapping.test.md) | `describe` |
| [AppShell.test](modules/AppShell.test.md) | `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md) | `services = hoisted`, `mock`, `mock`, `describe` |
| [AppSidebar.test](modules/AppSidebar.test.md) | `planningSummaryMock = hoisted`, `triageServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [AppTopNav.test](modules/AppTopNav.test.md) | `planningSummaryMock = hoisted`, `triageServiceMock = hoisted`, `scopeServiceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [BareLayout.test](modules/BareLayout.test.md) | `describe` |
| [CommandMenu.test](modules/CommandMenu.test.md) | `lookup = hoisted`, `mock`, `projects = hoisted`, `mock`, `savedViews = hoisted`, `mock`, `iterations = hoisted`, `mock`, `describe` |
| [ContextHelp.test](modules/ContextHelp.test.md) | `describe` |
| [ScopeBar.test](modules/ScopeBar.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [identityBanners.test](modules/identityBanners.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe` |
| [planProgressPlacement.test](modules/planProgressPlacement.test.md) | `mocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [shellViewport.test](modules/shellViewport.test.md) | `planningSummaryMock = hoisted`, `scopeServiceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe`, `describe` |
| [CapacityIssueList.test](modules/CapacityIssueList.test.md) | `close = hoisted`, `mock`, `describe` |
| [PlanReturnBar.test](modules/PlanReturnBar.test.md) | `describe` |
| [PlanScheduleSection](modules/PlanScheduleSection.md) | `ADVISORY_CAPACITY_ISSUE_CODES = Set` |
| [PlanShareSection.test](modules/PlanShareSection.test.md) | `service = hoisted`, `mock`, `describe` |
| [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md) | `reader = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md) | `describe` |
| [ProjectForm.test](modules/ProjectForm.test.md) | `teamOptions = hoisted`, `mock`, `projects = hoisted`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `beforeEach`, `describe` |
| [ProjectForm](modules/ProjectForm.md) | `projectStatusValues = map`, `projectHealthValues = map` |
| [ProjectIterationsSection.test](modules/ProjectIterationsSection.test.md) | `mock`, `mock`, `describe` |
| [ProjectReleasesTab.test](modules/ProjectReleasesTab.test.md) | `it` |
| [ProjectTaskTree.test](modules/ProjectTaskTree.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [ProjectTaskTree](modules/ProjectTaskTree.md) | `t = bind` |
| [RoadmapView.test](modules/RoadmapView.test.md) | `projectServiceMock = hoisted`, `mock`, `describe` |
| [TimeEntriesReport.test](modules/TimeEntriesReport.test.md) | `capability = hoisted`, `mock`, `it` |
| [projectDetailShared](modules/projectDetailShared.md) | `t = bind` |
| [projectStatusStyles.test](modules/projectStatusStyles.test.md) | `describe` |
| [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md) | `requestSourceServiceMock = hoisted`, `mock`, `describe` |
| [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md) | `t = bind` |
| [AdminAccessGate.test](modules/AdminAccessGate.test.md) | `mock`, `describe` |
| [AdminAccessPanel.test](modules/AdminAccessPanel.test.md) | `server = fn`, `describe` |
| [AdminKeyUsagePanel.test](modules/AdminKeyUsagePanel.test.md) | `describe` |
| [AdminMembersPanel.test](modules/AdminMembersPanel.test.md) | `describe` |
| [AgentAccessPanel.test](modules/AgentAccessPanel.test.md) | `agentAccessHookMock = hoisted`, `agentAccessStorageMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [AgentTeamStepList](modules/AgentTeamStepList.md) | `MANIFEST_STEPS = Set` |
| [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md) | `service = hoisted`, `mock`, `later = toISOString`, `describe` |
| [EffortModifierCard.test](modules/EffortModifierCard.test.md) | `describe` |
| [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md) | `adminAccessMock = hoisted`, `emailSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md) | `githubServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md) | `adminAccessMock = hoisted`, `outboundWebhookServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md) | `agentServiceMock = hoisted`, `mock`, `describe` |
| [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md) | `adminAccessMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md) | `adminAccessMock = hoisted`, `schedulingRulesServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SchedulingRulesSettings](modules/SchedulingRulesSettings.md) | `SETTINGS_ROW_ID = Symbol` |
| [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md) | `health = hoisted`, `mock`, `describe` |
| [SettingsUnsavedBar.test](modules/SettingsUnsavedBar.test.md) | `it`, `it`, `it` |
| [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md) | `labelServiceMock = hoisted`, `templateServiceMock = hoisted`, `toastMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md) | `mock`, `it` |
| [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md) | `describe` |
| [settingsFieldLabels.test](modules/settingsFieldLabels.test.md) | `describe` |
| [sharedUnlock](modules/sharedUnlock.md) | `SharedUnlockContext = createContext`, `SettingsReadOnlyContext = createContext` |
| [AssigneePicker.test](modules/AssigneePicker.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md) | `service = hoisted`, `mock`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it` |
| [DefinitionReasonsChip.test](modules/DefinitionReasonsChip.test.md) | `describe`, `describe` |
| [DeliveryDependencies.test](modules/DeliveryDependencies.test.md) | `mocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md) | `service = hoisted`, `tasks = hoisted`, `mock`, `mock`, `onTaskUpdated = fn`, `beforeEach`, `describe` |
| [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md) | `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [KanbanBoard.test](modules/KanbanBoard.test.md) | `dragState = hoisted`, `taskServiceMock = hoisted`, `teamServiceMock = hoisted`, `planningMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [KanbanColumn.test](modules/KanbanColumn.test.md) | `mock`, `mock`, `describe`, `describe`, `describe` |
| [MetricCount.test](modules/MetricCount.test.md) | `service = hoisted`, `mock`, `describe` |
| [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md) | `lookup = hoisted`, `mock`, `mock`, `beforeEach`, `it`, `it` |
| [PersonCapacity.test](modules/PersonCapacity.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it`, `it`, `it.each([
    ['observe', true],
    ['full', false],
] as const)` |
| [PipelineTaskEvidence](modules/PipelineTaskEvidence.md) | `RUN_STATUSES = Set`, `MODEL_TRUST_STATES = Set` |
| [PipelineView](modules/PipelineView.md) | `HUMAN_GATED_STAGES = Set` |
| [QuickCapture.test](modules/QuickCapture.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it`, `it` |
| [RefusalNextStepNote.test](modules/RefusalNextStepNote.test.md) | `describe` |
| [SavedViewsControl](modules/SavedViewsControl.md) | `t = bind` |
| [StoppedWork.test](modules/StoppedWork.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md) | `describe` |
| [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md) | `t = bind` |
| [TaskApprovalsPanel.test](modules/TaskApprovalsPanel.test.md) | `service = hoisted`, `mock`, `describe` |
| [TaskBriefEditor.test](modules/TaskBriefEditor.test.md) | `describe` |
| [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskBulkReassign.test](modules/TaskBulkReassign.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskDependencySelector](modules/TaskDependencySelector.md) | `t = bind` |
| [TaskDiscussion.test](modules/TaskDiscussion.test.md) | `service = hoisted`, `mock`, `describe`, `describe` |
| [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `it`, `it.each(['labels', 'brief', 'effort'])`, `it`, `it`, `it` |
| [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md) | `history = hoisted`, `briefs = hoisted`, `reviews = hoisted`, `mock`, `describe`, `it`, `it` |
| [TaskFiltersBar.test](modules/TaskFiltersBar.test.md) | `mock`, `mock`, `mock`, `describe` |
| [TaskForm.focusField.test](modules/TaskForm.focusField.test.md) | `api = hoisted`, `mock`, `mock`, `describe` |
| [TaskForm.test](modules/TaskForm.test.md) | `api = hoisted`, `mock`, `describe`, `describe` |
| [TaskFormSections.test](modules/TaskFormSections.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskList.test](modules/TaskList.test.md) | `taskServiceMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `teamMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `describe`, `describe`, `describe`, `describe` |
| [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md) | `mock`, `mock`, `describe` |
| [TaskPostponement.test](modules/TaskPostponement.test.md) | `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [TaskReadView.brief.test](modules/TaskReadView.brief.test.md) | `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `it.each(['en', 'ru'])`, `it`, `it.each(['en', 'ru'])`, `it.each([
    ['an open task', task],
    ['a closed task that was not accepted', { ...task, status: 'closed', accepted_at: null, is_accepted: false } as Task],
])` |
| [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `task = fixture`, `other = fixture`, `beforeEach`, `describe` |
| [TaskReadView.test](modules/TaskReadView.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |
| [TaskReassign.capability.test](modules/TaskReassign.capability.test.md) | `tasks = hoisted`, `scope = hoisted`, `mock`, `mock`, `agents = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskReassign.test](modules/TaskReassign.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe` |
| [TaskRecordAcceptance.test](modules/TaskRecordAcceptance.test.md) | `mock`, `mock`, `describe` |
| [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md) | `mock`, `mock`, `describe`, `describe` |
| [TaskReviewHistory.test](modules/TaskReviewHistory.test.md) | `mock`, `it` |
| [TaskRow.test](modules/TaskRow.test.md) | `describe` |
| [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md) | `service = hoisted`, `iterations = hoisted`, `mock`, `mock`, `describe` |
| [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md) | `taskServiceMock = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [TaskTimelinePanel](modules/TaskTimelinePanel.md) | `t = bind`, `LOOPBACK_HOSTS = Set` |
| [TaskWorkPanel.test](modules/TaskWorkPanel.test.md) | `mock`, `mock`, `onNavigate = fn`, `describe`, `it`, `describe`, `describe`, `describe`, `it`, `describe` |
| [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md) | `service = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it.each([true, false])`, `it`, `it.each([['observe', true], ['full', false]] as const)` |
| [assigneeDisplay.test](modules/assigneeDisplay.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [taskDraftStorage.test](modules/taskDraftStorage.test.md) | `it` |
| [useDraftDismissal.test](modules/useDraftDismissal.test.md) | `it`, `describe`, `it` |
| [useSavedViewManager](modules/useSavedViewManager.md) | `t = bind` |
| [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md) | `agentServiceMock = hoisted`, `useAdminAccessMock = hoisted`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [AgentModelAdministration.test](modules/AgentModelAdministration.test.md) | `agentAccessMock = hoisted`, `adminAccessMock = hoisted`, `cleanupService = hoisted`, `mock`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md) | `mock`, `mock`, `mock`, `service = mocked`, `teams = mocked`, `beforeEach`, `afterEach`, `describe` |
| [ConnectAgentSteps](modules/ConnectAgentSteps.md) | `PACKAGE_ISSUES = Map` |
| [ConnectionSteps.test](modules/ConnectionSteps.test.md) | `catalogMock = hoisted`, `mock`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [IdentityChangeRemedy.test](modules/IdentityChangeRemedy.test.md) | `server = fn`, `describe` |
| [ImportTeamModal.test](modules/ImportTeamModal.test.md) | `roster = hoisted`, `mock`, `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |
| [ModelCardManagement.test](modules/ModelCardManagement.test.md) | `service = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe` |
| [ModelCardsView.test](modules/ModelCardsView.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [ModelQuotaLinks.test](modules/ModelQuotaLinks.test.md) | `mock`, `it`, `it` |
| [OperatingTeams.test](modules/OperatingTeams.test.md) | `service = hoisted`, `mock`, `describe` |
| [ProfileMergeDialog.test](modules/ProfileMergeDialog.test.md) | `teamServiceMock = hoisted`, `mock`, `describe` |
| [ProfileMergeDialog](modules/ProfileMergeDialog.md) | `KNOWN_CONFLICTS = Set` |
| [QuotaAdministration.test](modules/QuotaAdministration.test.md) | `service = hoisted`, `mock`, `roster = hoisted`, `mock`, `describe`, `describe` |
| [TaskModelPicker.test](modules/TaskModelPicker.test.md) | `tasks = hoisted`, `agent = hoisted`, `mock`, `mock`, `beforeEach`, `describe` |
| [TeamProfileManager.test](modules/TeamProfileManager.test.md) | `teamServiceMock = hoisted`, `planningMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `apiMock = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [directoryModel.test](modules/directoryModel.test.md) | `NOW = parse`, `describe`, `describe`, `describe` |
| [TriageList.test](modules/TriageList.test.md) | `describe` |
| [triageUtils.test](modules/triageUtils.test.md) | `describe` |
| [triageUtils](modules/triageUtils.md) | `t = bind` |
| [FilterBar.test](modules/FilterBar.test.md) | `describe` |
| [MasterProgress.test](modules/MasterProgress.test.md) | `describe` |
| [OverflowMenu.test](modules/OverflowMenu.test.md) | `describe` |
| [PageLayout.test](modules/PageLayout.test.md) | `describe` |
| [PageToolbar.layout.test](modules/PageToolbar.layout.test.md) | `css = readFileSync`, `describe` |
| [PageToolbar.test](modules/PageToolbar.test.md) | `describe` |
| [ViewSwitch.test](modules/ViewSwitch.test.md) | `describe` |
| [tone.test](modules/tone.test.md) | `describe` |
| [agentDispatch.test](modules/agentDispatch.test.md) | `describe` |
| [connectAgent.test](modules/connectAgent.test.md) | `describe`, `describe`, `describe`, `describe`, `describe` |
| [connectAgent](modules/connectAgent.md) | `runtimeSpellings = Map`, `RESUMABLE = Set` |
| [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md) | `SECRET_FIELDS = Set` |
| [manifestCodes.test](modules/manifestCodes.test.md) | `describe`, `describe` |
| [manifestLocations.test](modules/manifestLocations.test.md) | `describe`, `describe`, `describe` |
| [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md) | `describe` |
| [agentTeamSetup_masters](modules/agentTeamSetup_masters.md) | `AGENT_TEAM_STEP_DEFINITIONS = map` |
| [runtimeOfMember.test](modules/runtimeOfMember.test.md) | `describe` |
| [statusScopes.test](modules/statusScopes.test.md) | `describe` |
| [FirstRunLanding.test](modules/FirstRunLanding.test.md) | `projects = hoisted`, `mock`, `describe` |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | `server = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [GetStartedPanel.test](modules/GetStartedPanel.test.md) | `server = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe` |
| [NextStepEmptyState.test](modules/NextStepEmptyState.test.md) | `progress = hoisted`, `mock`, `afterEach`, `describe` |
| [getStartedVisibility](modules/getStartedVisibility.md) | `useGetStartedVisibility = create` |
| [sampleProject.test](modules/sampleProject.test.md) | `mock`, `mock`, `queryClients = Set`, `beforeEach`, `afterEach`, `describe` |
| [sampleProjectStore](modules/sampleProjectStore.md) | `useSampleProject = create` |
| [setupReturn](modules/setupReturn.md) | `useSetupReturn = create` |
| [AccountMenu.test](modules/AccountMenu.test.md) | `service = hoisted`, `mock`, `team = hoisted`, `mock`, `topBarMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md) | `describe` |
| [IdentityProvider.language.test](modules/IdentityProvider.language.test.md) | `service = hoisted`, `mock`, `settingsService = hoisted`, `mock`, `describe`, `describe` |
| [IdentityProvider.test](modules/IdentityProvider.test.md) | `service = hoisted`, `mock`, `describe`, `describe`, `describe` |
| [StepUpPrompt.test](modules/StepUpPrompt.test.md) | `server = fn`, `describe` |
| [accountMenuRow](modules/accountMenuRow.md) | `AccountMenuRowContext = createContext` |
| [identityContext](modules/identityContext.md) | `IdentityContext = createContext` |
| [useReadOnly.test](modules/useReadOnly.test.md) | `describe`, `describe` |
| [mutationFeedback.test](modules/mutationFeedback.test.md) | `describe` |
| [overviewSignals.test](modules/overviewSignals.test.md) | `describe`, `describe`, `describe`, `describe` |
| [overviewSignals](modules/overviewSignals.md) | `DONE_STATUSES = Set` |
| [planningMasters_masters.test](modules/planningMasters_masters.test.md) | `describe` |
| [planCheckpoints.test](modules/planCheckpoints.test.md) | `describe` |
| [planProgress.test](modules/planProgress.test.md) | `describe` |
| [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md) | `describe` |
| [planningNavigationInvalidation](modules/planningNavigationInvalidation.md) | `READINESS_INPUT_QUERY_ROOTS = Set` |
| [planningTaskIssues.test](modules/planningTaskIssues.test.md) | `describe`, `describe`, `describe` |
| [usePlanningReadiness.test](modules/usePlanningReadiness.test.md) | `serviceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [taskViewParams.test](modules/taskViewParams.test.md) | `describe` |
| [backlogScope.test](modules/backlogScope.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [namedIteration.test](modules/namedIteration.test.md) | `describe` |
| [planningLinks.test](modules/planningLinks.test.md) | `iterationServiceMock = hoisted`, `planShareServiceMock = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [planningScope.test](modules/planningScope.test.md) | `serviceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [scopeStore](modules/scopeStore.md) | `migrateLegacyIterationStorage`, `useScopeStore = create<ScopeStore>()` |
| [scopedPages.test](modules/scopedPages.test.md) | `iterationServiceMock = hoisted`, `ganttServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `projectServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [useScopeLink.test](modules/useScopeLink.test.md) | `describe` |
| [useWorkScope.test](modules/useWorkScope.test.md) | `iterationServiceMock = hoisted`, `mock`, `describe` |
| [workScope.test](modules/workScope.test.md) | `describe`, `describe`, `describe` |
| [taskTransitions.test](modules/taskTransitions.test.md) | `it` |
| [useLiveWindow.test](modules/useLiveWindow.test.md) | `it`, `it.each([0, -1, NaN, undefined])`, `it`, `it`, `it` |
| [workQueryFreshness.test](modules/workQueryFreshness.test.md) | `cases = flatMap`, `it.each(cases)`, `it.each(['plan-assignment', 'plan-schedule-workloads'])` |
| [workQueryFreshness](modules/workQueryFreshness.md) | `WORKSPACE_QUERY_POLICIES = fromEntries` |
| [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md) | `it.each(['hidden', 'disabled', 'unauthorized', 'too-many-pages'])`, `it`, `it`, `it`, `it` |
| [useAdminView.test](modules/useAdminView.test.md) | `describe` |
| [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md) | `describe` |
| [emptyStates.test](modules/emptyStates.test.md) | `describe` |
| [englishNames.test](modules/englishNames.test.md) | `describe` |
| [formatsAndWording.test](modules/formatsAndWording.test.md) | `english = flatten`, `describe` |
| [i18n.test](modules/i18n.test.md) | `describe` |
| [nextStepKinds.test](modules/nextStepKinds.test.md) | `describe` |
| [planWork.test](modules/planWork.test.md) | `describe` |
| [russianNames.test](modules/russianNames.test.md) | `ALLOWED_STRINGS = Set`, `describe` |
| [seedDisplay.test](modules/seedDisplay.test.md) | `LATIN_WORD_ALLOW_LIST = Set`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [workflowVocabulary.test](modules/workflowVocabulary.test.md) | `describe` |
| [src_main](modules/src_main.md) | `queryClient = QueryClient`, `router = createBrowserRouter`, `render` |
| [CalendarRedirect.test](modules/CalendarRedirect.test.md) | `it` |
| [LegacyRedirect.test](modules/LegacyRedirect.test.md) | `describe` |
| [destinations.test](modules/destinations.test.md) | `describe`, `describe`, `describe`, `describe` |
| [destinations](modules/destinations.md) | `DESTINATIONS = flatMap` |
| [helpContexts.test](modules/helpContexts.test.md) | `describe` |
| [legacyPaths.check.test](modules/legacyPaths.check.test.md) | `describe` |
| [legacyPaths](modules/legacyPaths.md) | `CURRENT_PATHS = Set` |
| [scopeParams.check.test](modules/scopeParams.check.test.md) | `describe`, `describe`, `describe` |
| [workspaces.test](modules/workspaces.test.md) | `describe` |
| [AnalyticsPage.test](modules/AnalyticsPage.test.md) | `metrics = hoisted`, `usage = hoisted`, `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [GanttPage.test](modules/GanttPage.test.md) | `ganttServiceMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `snapshotServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [LandingPage.test](modules/LandingPage.test.md) | `it`, `it` |
| [MyWorkPage.test](modules/MyWorkPage.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `it`, `it`, `it`, `it`, `it`, `describe`, `describe`, `it.each(['active', 'queued', 'blocked', 'awaiting_review', 'review'])`, `it`, `it.each(['active', 'inbox'])`, `it`, `it`, `it`, `describe` |
| [NativeConnectionPage.test](modules/NativeConnectionPage.test.md) | `service = hoisted`, `mock`, `request = repeat`, `describe`, `describe` |
| [OverviewPage.test](modules/OverviewPage.test.md) | `api = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md) | `agentServiceMock = hoisted`, `useAdminAccessMock = hoisted`, `useAgentAccessMock = hoisted`, `mock`, `useKeylessReaderMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [PlanIterations.test](modules/PlanIterations.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [PlanPage.test](modules/PlanPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `scheduleReady = summary`, `describe`, `describe`, `describe` |
| [PlanSharePage.test](modules/PlanSharePage.test.md) | `planShareServiceMock = hoisted`, `mock`, `describe` |
| [ProjectDetailPage.test](modules/ProjectDetailPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `it`, `it`, `describe` |
| [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `it.each([
    ['closed', [task(1, 'closed'), task(2, 'closed')]],
    ['resolved', [task(1, 'resolved')]],
    ['canceled', [task(1, 'active', 'canceled')]],
    ['superseded', [task(1, 'planned', 'superseded')]],
    ['empty', []],
])`, `it`, `it.each([
    ['en', 1, '1 linked task still needs resolution.'],
    ['en', 2, '2 linked tasks still need resolution.'],
    ['ru', 1, '1 связанная задача ещё требует решения.'],
    ['ru', 2, '2 связанные задачи ещё требуют решения.'],
    ['ru', 5, '5 связанных задач ещё требуют решения.'],
])`, `it`, `it`, `it`, `it`, `it`, `it`, `it.each(['project', 'release'] as const)`, `it`, `it`, `it`, `it`, `it`, `it`, `it.each([['observe', true], ['full', false]] as const)` |
| [ProjectsPage.test](modules/ProjectsPage.test.md) | `projectServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `planningInputServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md) | `api = hoisted`, `mock`, `it`, `it`, `it.each([['observe', true], ['full', false]] as const)` |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | `adminAccessMock = hoisted`, `mock`, `emailMock = hoisted`, `mock`, `healthMock = hoisted`, `mock`, `calendarServiceMock = hoisted`, `planningMock = hoisted`, `mock`, `mock`, `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.test](modules/SettingsPage.test.md) | `themeStoreMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [SettingsPage](modules/SettingsPage.md) | `SETTINGS_SECTIONS = flatMap` |
| [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md) | `{ field, selfLockingField } = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.board.test](modules/TasksPage.board.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md) | `api = hoisted`, `access = hoisted`, `readerAccess = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.test](modules/TasksPage.test.md) | `iterationServiceMock = hoisted`, `workScopeMock = hoisted`, `savedViewServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe`, `passStyles = Map`, `describe`, `describe` |
| [TeamPage.test](modules/TeamPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [TeamPage.transport.test](modules/TeamPage.transport.test.md) | `services = hoisted`, `mock`, `mock`, `describe` |
| [TriagePage.test](modules/TriagePage.test.md) | `api = hoisted`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |
| [destinationEmptyStates.test](modules/destinationEmptyStates.test.md) | `beforeEach`, `afterEach`, `describe` |
| [agentService.contract.test](modules/agentService.contract.test.md) | `api = hoisted`, `mock`, `contract = loadContract`, `beforeEach`, `digest = repeat`, `describe`, `describe`, `describe` |
| [agentService.refusal.test](modules/agentService.refusal.test.md) | `ended = fn`, `describe` |
| [agentService.test](modules/agentService.test.md) | `mock`, `mockedApi = mocked`, `describe` |
| [api.stepUp.test](modules/api.stepUp.test.md) | `server = fn`, `describe`, `describe` |
| [api](modules/api.md) | `removeLegacyAdminApiKey`, `api = create`, `use`, `use` |
| [ganttService.test](modules/ganttService.test.md) | `api = hoisted`, `mock`, `beforeEach`, `describe` |
| [planningInputService.test](modules/planningInputService.test.md) | `mock`, `beforeEach`, `it`, `it`, `it.each([
    { complete: false }, { resource_id: 8 }, { expected_revisions: { 1: 0 } },
    { expected_revisions: { 1: true } }, { expected_revisions: { '-1': 4 } }, { resource: { id: 8 } },
])` |
| [snapshotVersions.test](modules/snapshotVersions.test.md) | `mock`, `it` |
| [stepUp](modules/stepUp.md) | `listeners = Set` |
| [supplierQuotaService.contract.test](modules/supplierQuotaService.contract.test.md) | `api = hoisted`, `mock`, `contract = loadContract`, `beforeEach`, `describe`, `describe` |
| [taskDependencyVersions.test](modules/taskDependencyVersions.test.md) | `mock`, `it` |
| [teamService.contract.test](modules/teamService.contract.test.md) | `api = hoisted`, `mock`, `contract = loadContract`, `beforeEach`, `describe`, `describe`, `describe` |
| [timeEntryService.test](modules/timeEntryService.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [iterationStore.test](modules/iterationStore.test.md) | `describe`, `describe`, `describe` |
| [iterationStore](modules/iterationStore.md) | `useIterationStore = assign` |
| [themeStore](modules/themeStore.md) | `useThemeStore = create<ThemeState>()` |
| [colorRoles.test](modules/colorRoles.test.md) | `css = readFileSync`, `describe` |
| [planning-masters.test](modules/planning-masters.test.md) | `planningMastersCss = readFileSync`, `agentTeamMasterSource = readFileSync`, `describe`, `describe` |
| [accessibilityInvariants.test](modules/accessibilityInvariants.test.md) | `afterEach`, `describe`, `BARE_ROUTES = Set`, `describe` |
| [apiContract](modules/apiContract.md) | `BODY_METHODS = Set` |
| [ganttChrome.test](modules/ganttChrome.test.md) | `services = hoisted`, `mock`, `mock`, `it` |
| [lintRules.test](modules/lintRules.test.md) | `eslint = ESLint`, `describe` |
| [pageChrome.test](modules/pageChrome.test.md) | `afterEach`, `describe` |
| [renderWithProviders.test](modules/renderWithProviders.test.md) | `describe` |
| [scopedPageRender.test](modules/scopedPageRender.test.md) | `describe` |
| [setup](modules/setup.md) | `configure`, `afterEach` |
| [taskServiceMock.test](modules/taskServiceMock.test.md) | `mock`, `describe` |
| [apiError.personProfile.test](modules/apiError.personProfile.test.md) | `describe` |
| [apiError.routing.test](modules/apiError.routing.test.md) | `describe` |
| [commandReason.test](modules/commandReason.test.md) | `describe` |
| [copyText.test](modules/copyText.test.md) | `describe` |
| [focusLifecycle.test](modules/focusLifecycle.test.md) | `describe` |
| [modelRouting.test](modules/modelRouting.test.md) | `describe` |
| [modelRouting](modules/modelRouting.md) | `ADVANCED_REASON_CODES = Set`, `INDEPENDENT_REASON_CODES = Set`, `STANDARD_REVIEW_REASON_CODES = Set` |
| [savedViewState.test](modules/savedViewState.test.md) | `describe` |
| [taskFilters.test](modules/taskFilters.test.md) | `describe`, `describe`, `describe`, `describe`, `describe` |
| [teamMemberLabels](modules/teamMemberLabels.md) | `t = bind` |
| [visibleWork.test](modules/visibleWork.test.md) | `it`, `it`, `it` |
| [vitest.config](modules/vitest.config.md) | `workerCap = parseInt` |
| [build_agent_skills](modules/build_agent_skills.md) | `SEMVER_RE = re.compile`, `SKILL_NAME_RE = re.compile`, `COMPATIBILITY_RE = re.compile`, `MARKDOWN_LINK_RE = re.compile`, `URL_RE = re.compile` |
| [build_frontend_image_identity](modules/build_frontend_image_identity.md) | `[artifactRootArg, sourceRevision, outputArg] = slice`, `artifactRoot = resolve`, `output = resolve`, `digest = createHash` |
| [android_web_peer](modules/android_web_peer.md) | `[origin, task, nonce] = slice`, `on`, `on` |
| [apt_runtime](modules/apt_runtime.md) | `UNUSED_RUNNER_HOSTS = frozenset` |
| [browser_managed_work](modules/browser_managed_work.md) | `on`, `on` |
| [browser_performance](modules/browser_performance.md) | `on` |
| [browser_write_readback](modules/browser_write_readback.md) | `on` |
| [check_markdown_links](modules/check_markdown_links.md) | `LINK_PATTERN = re.compile` |
| [check_postgresql_documentation](modules/check_postgresql_documentation.md) | `sys.path.insert`, `DOCUMENTS = tuple`, `LINK_PATTERN = re.compile`, `SHELL_FENCE_PATTERN = re.compile`, `LIVE_SQLITE_COPY_PATTERN = re.compile` |
| [classify_change_scope](modules/classify_change_scope.md) | `sys.path.insert`, `CLASSIFIED_EVENTS = frozenset` |
| [run_disposable_checks](modules/run_disposable_checks.md) | `SHARED_FRONTEND_FILES = tuple` |
| [select_backend_tests](modules/select_backend_tests.md) | `WIKI_DIR = PurePosixPath`, `TEST_ROOT = PurePosixPath`, `SHARED_FILES = frozenset`, `SHARED_NAMES = frozenset`, `ROOT_PACKAGES = frozenset`, `GENERIC_NAMES = frozenset`, `_TOKEN = re.compile` |
| [serve_disposable_oidc](modules/serve_disposable_oidc.md) | `url = assert_safe_test_database_url`, `issuer = os.environ.get`, `key = rsa.generate_private_key`, `jwk = json.loads`, `jwk['kid'] = 'disposable-key'`, `app = FastAPI` |
| [test_apt_runtime](modules/test_apt_runtime.md) | `sys.path.insert` |
| [test_check_markdown_links](modules/test_check_markdown_links.md) | `sys.path.insert` |
| [test_ci_runtime](modules/test_ci_runtime.md) | `sys.path.insert` |
| [test_classify_change_scope](modules/test_classify_change_scope.md) | `sys.path.insert` |
| [test_frontend_outside_reads](modules/test_frontend_outside_reads.md) | `sys.path.insert`, `PATH_CALL = re.compile`, `URL_CALL = re.compile`, `LITERAL = re.compile` |
| [test_native_runtimes](modules/test_native_runtimes.md) | `sys.path.insert` |
| [test_select_backend_tests](modules/test_select_backend_tests.md) | `sys.path.insert` |
| [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md) | `sys.path.insert` |
| [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md) | `WIKI_DIRECTORY = Path` |
| [start_demo_workspace](modules/start_demo_workspace.md) | `sys.path.insert` |
| [collect](modules/collect.md) | `sys.path.insert` |
| [compare](modules/compare.md) | `sys.path.insert` |
| [finalize](modules/finalize.md) | `sys.path.insert` |
| [qualify](modules/qualify.md) | `sys.path.insert`, `IMAGE_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `RUN_GATES = frozenset`, `REPORT_GATES = frozenset`, `SHA256_PATTERN = re.compile` |
| [resilience](modules/resilience.md) | `sys.path.insert` |
| [run](modules/run.md) | `sys.path.insert`, `RETRYABLE_STATUSES = frozenset` |
| [seal](modules/seal.md) | `sys.path.insert` |
| [seed](modules/seed.md) | `sys.path.insert` |
| [explorer_cards](modules/explorer_cards.md) | `DEFAULT_CARDS = Path(__file__).with_name` |
| [export_acceptance_artifacts](modules/export_acceptance_artifacts.md) | `sys.path.insert` |
| [record_release_deployment](modules/record_release_deployment.md) | `ENVIRONMENT_PATTERN = re.compile`, `REVISION_PATTERN = re.compile`, `DIGEST_PATTERN = re.compile`, `RECOVERY_POINT_PATTERN = re.compile` |
| [seed_adoption_env](modules/seed_adoption_env.md) | `NAME = re.compile` |

## Factory / wiring

<!-- Heuristic, name-based detection of app-factory / wiring functions. -->

| Function | Kind | Module |
|----------|------|--------|
| `create_agent_assignment` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_model_binding` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_model_catalog_entry` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_project_update` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_model_card` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_iteration` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_milestone` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_profile` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_project` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_task` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_team_member` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_vacation` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_project_backlog_task` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_release_github_link` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_request_source_link` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_task` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_task_github_link` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_task_routing_assessment` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_triage_item` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_mcp_http_app` | factory | [mcp_server](modules/mcp_server.md) |
| `create_mcp_server` | factory | [mcp_server](modules/mcp_server.md) |
| `create_agent_actor` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_assignment` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_project_update` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_task` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_model_binding` | factory | [agent_catalog](modules/agent_catalog.md) |
| `create_agent_model_catalog_entry` | factory | [agent_catalog](modules/agent_catalog.md) |
| `create_model_card` | factory | [agent_catalog](modules/agent_catalog.md) |
| `create_iteration` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_planning_task` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_planning_triage_item` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_profile` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_project` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_project_milestone` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_task_routing_assessment` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_team_member` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_vacation` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_calendar` | factory | [calendars](modules/calendars.md) |
| `create_absence` | factory | [routers_capacity](modules/routers_capacity.md) |
| `create_task_comment` | factory | [routers_discussion](modules/routers_discussion.md) |
| `create_github_status_automation_rule` | factory | [routers_github](modules/routers_github.md) |
| `create_web_intake_item` | factory | [routers_intake](modules/routers_intake.md) |
| `create_iteration` | factory | [iterations](modules/iterations.md) |
| `create_iteration_series` | factory | [iterations](modules/iterations.md) |
| `create_label` | factory | [labels](modules/labels.md) |
| `create_label_group` | factory | [labels](modules/labels.md) |
| `create_team` | factory | [routers_operating_teams](modules/routers_operating_teams.md) |
| `create_outbound_webhook_target` | factory | [outbound_webhooks](modules/outbound_webhooks.md) |
| `create_plan_share` | factory | [plan_shares](modules/plan_shares.md) |
| `create_initiative` | factory | [projects](modules/projects.md) |
| `create_project` | factory | [projects](modules/projects.md) |
| `create_project_milestone` | factory | [projects](modules/projects.md) |
| `create_project_release` | factory | [projects](modules/projects.md) |
| `create_project_update` | factory | [projects](modules/projects.md) |
| `create_request_source_link` | factory | [request_sources](modules/request_sources.md) |
| `create_saved_view` | factory | [saved_views](modules/saved_views.md) |
| `create_supplier_account` | factory | [supplier_accounts](modules/supplier_accounts.md) |
| `create_backlog_task` | factory | [routers_task_domain](modules/routers_task_domain.md) |
| `create_subtask` | factory | [tasks](modules/tasks.md) |
| `create_task` | factory | [tasks](modules/tasks.md) |
| `create_task_external_link` | factory | [tasks](modules/tasks.md) |
| `create_task_github_external_link` | factory | [tasks](modules/tasks.md) |
| `create_team_member` | factory | [routers_team](modules/routers_team.md) |
| `create_team_member_profile` | factory | [routers_team](modules/routers_team.md) |
| `create_team_member_profile_skill` | factory | [routers_team](modules/routers_team.md) |
| `create_template` | factory | [templates](modules/templates.md) |
| `create_entry` | factory | [time_entries](modules/time_entries.md) |
| `create_triage_item` | factory | [routers_triage](modules/routers_triage.md) |
| `setup_exception_handlers` | wiring | [exceptions](modules/exceptions.md) |
| `configure_database` | wiring | [conftest](modules/conftest.md) |
| `create_agent` | factory | [test_agent_admin_read](modules/test_agent_admin_read.md) |
| `create_agent` | factory | [test_agent_admin_session](modules/test_agent_admin_session.md) |
| `setup_request` | wiring | [test_agent_team_removal](modules/test_agent_team_removal.md) |
| `create_lanes` | factory | [test_iteration_dispatch](modules/test_iteration_dispatch.md) |
| `setup` | wiring | [test_iteration_publish](modules/test_iteration_publish.md) |
| `create_empty_project_as_owner` | factory | [test_managed_authority](modules/test_managed_authority.md) |
| `create_project` | factory | [test_pm_harnesses_and_ownership](modules/test_pm_harnesses_and_ownership.md) |
| `setup` | wiring | [test_pm_harnesses_and_ownership](modules/test_pm_harnesses_and_ownership.md) |
| `create_release` | factory | [test_release_deployments](modules/test_release_deployments.md) |
| `create_task` | factory | [test_task_routing_consistency](modules/test_task_routing_consistency.md) |
| `create_actor` | factory | [create_agent_actor](modules/create_agent_actor.md) |

## Notes

This page presents a static dependency projection. Lazy imports, conditional initialization, and runtime side effects can change the effective order.

The authority and command modules are cross-cutting runtime boundaries. Intentional late imports connect the model registry, task services, recovery and identity without treating static cycles as proof of runtime order. The extraction remains bounded; unsupported Kotlin/shell sources and unsupported YAML candidates require direct source evidence.

Task, brief, status and recovery services use deliberate late imports to share command ownership without eager initialization cycles. The triage draft projection invokes the canonical renderer at serialization time. Bounded UI detail remains separate from the full graph used for assigned execution and scheduling.

Recovery models register the task deletion hook; the task recovery helper imports TaskService lazily to reuse command version reservations. This keeps the model-registration side effect explicit without treating static import order as runtime execution order.

Database creation order is explicit in the initial Alembic revision and is separate from this module-import projection. PostgreSQL cyclic foreign keys are installed after all participating tables exist; SQLite creates the inline references without inserting application rows.

Delivery and discussion model imports register flush listeners. The command owner invokes delivery reconciliation and outbox enqueue after flushing and before commit; previews roll back the same work. Outbound dispatch imports the discussion sink lazily, and the sink uses the existing transport error type lazily to avoid eager initialization cycles. Typed transfer references remain present where aggregate constraints forbid staging them as null.

NativeSessionService reuses IdentityService session issuance and the command transaction owner. Native exchange locks the principal before its approving browser session to align with account revocation. The Android session and cookie implementation requires direct platform evidence because Kotlin extraction is unavailable in the configured analyzer.

The browser route registry exposes loader functions. React requests the corresponding page module when a destination is opened, so the static import diagram alone does not describe the browser’s initial bundle.
