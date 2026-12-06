# Load order

Topological module load / startup order and import-time side effects.

## Load order

<!-- Dependency-first order: each module loads after the internal modules it imports. -->

TypeScript binding imports are possible startup constraints: their emission depends on compiler settings. Guaranteed-erased type imports are excluded. This is a static projection, not an emitted-JavaScript execution trace.

1. [agent_contract](modules/agent_contract.md)
2. [agent_key_file](modules/agent_key_file.md)
3. [autonomy_canonical](modules/autonomy_canonical.md)
4. [autonomy___init__](modules/autonomy___init__.md)
5. [loader](modules/loader.md)
6. [postgresql___init__](modules/postgresql___init__.md)
7. [topology](modules/topology.md)
8. [execution_mode](modules/execution_mode.md)
9. [signing](modules/signing.md)
10. [charter](modules/charter.md)
11. [contracts___init__](modules/contracts___init__.md)
12. [evidence](modules/evidence.md)
13. [leases](modules/leases.md)
14. [orchestration](modules/orchestration.md)
15. [preflight](modules/preflight.md)
16. [providers](modules/providers.md)
17. [status](modules/status.md)
18. [handoff](modules/handoff.md)
19. [build_identity](modules/build_identity.md)
20. [autonomy_server_acceptance](modules/autonomy_server_acceptance.md)
21. [acceptance_artifacts](modules/acceptance_artifacts.md)
22. [ci_scope](modules/ci_scope.md)
23. [agent_preflight](modules/agent_preflight.md)
24. [iteration_ci_jobs](modules/iteration_ci_jobs.md)
25. [iteration_ci](modules/iteration_ci.md)
26. [iteration_hook_process](modules/iteration_hook_process.md)
27. [iteration_profiles](modules/iteration_profiles.md)
28. [iteration_hooks](modules/iteration_hooks.md)
29. [iteration_watch](modules/iteration_watch.md)
30. [cli_server_acceptance](modules/cli_server_acceptance.md)
31. [commands](modules/commands.md)
32. [database_config](modules/database_config.md)
33. [config](modules/config.md)
34. [authority](modules/authority.md)
35. [database_migration_manifest](modules/database_migration_manifest.md)
36. [database_migration_cutover](modules/database_migration_cutover.md)
37. [cli_cutover](modules/cli_cutover.md)
38. [database_migration_closeout](modules/database_migration_closeout.md)
39. [cli_closeout](modules/cli_closeout.md)
40. [project_identity](modules/project_identity.md)
41. [allocation_identity](modules/allocation_identity.md)
42. [20260928_0001_initial_schema](modules/20260928_0001_initial_schema.md)
43. [20260930_0002_profile_capacity](modules/20260930_0002_profile_capacity.md)
44. [20260930_0003_delivery_dependencies](modules/20260930_0003_delivery_dependencies.md)
45. [20260930_0004_discussion](modules/20260930_0004_discussion.md)
46. [20261003_0005_native_connections](modules/20261003_0005_native_connections.md)
47. [20261004_0006_delivery_observations](modules/20261004_0006_delivery_observations.md)
48. [20261004_0007_execution_usage](modules/20261004_0007_execution_usage.md)
49. [20261007_0008_time_entries](modules/20261007_0008_time_entries.md)
50. [20261008_0009_project_identity](modules/20261008_0009_project_identity.md)
51. [20261009_0010_allocation_identity](modules/20261009_0010_allocation_identity.md)
52. [20261009_0011_profile_identity](modules/20261009_0011_profile_identity.md)
53. [20261111_0012_session_work_profile](modules/20261111_0012_session_work_profile.md)
54. [20261111_0013_local_comment_authors](modules/20261111_0013_local_comment_authors.md)
55. [20261115_0014_observer_sessions](modules/20261115_0014_observer_sessions.md)
56. [20261116_0015_agdash_link_provider](modules/20261116_0015_agdash_link_provider.md)
57. [20261116_0016_runtime_observations](modules/20261116_0016_runtime_observations.md)
58. [20261116_0017_run_harness_session](modules/20261116_0017_run_harness_session.md)
59. [20261120_0018_review_provenance](modules/20261120_0018_review_provenance.md)
60. [20261121_0019_execution_planning_window](modules/20261121_0019_execution_planning_window.md)
61. [20261121_0020_annual_calendar_coverage](modules/20261121_0020_annual_calendar_coverage.md)
62. [20261124_0021_maintenance_windows](modules/20261124_0021_maintenance_windows.md)
63. [20261124_0022_capacity_adjustments](modules/20261124_0022_capacity_adjustments.md)
64. [20261124_0023_task_replacements](modules/20261124_0023_task_replacements.md)
65. [20261124_0024_delivery_dependency_target_branch](modules/20261124_0024_delivery_dependency_target_branch.md)
66. [20261126_0025_catalog_local_first](modules/20261126_0025_catalog_local_first.md)
67. [20261126_0026_review_record_kind](modules/20261126_0026_review_record_kind.md)
68. [20261126_0027_task_postponements](modules/20261126_0027_task_postponements.md)
69. [20261126_0028_team_runtime_identity](modules/20261126_0028_team_runtime_identity.md)
70. [20261126_0029_catalog_effort](modules/20261126_0029_catalog_effort.md)
71. [20261127_0030_task_supersession](modules/20261127_0030_task_supersession.md)
72. [20261127_0031_routing_qualification_keys](modules/20261127_0031_routing_qualification_keys.md)
73. [20261127_0032_routing_calibration_contracts](modules/20261127_0032_routing_calibration_contracts.md)
74. [20261127_0033_project_routing_conflict_mode](modules/20261127_0033_project_routing_conflict_mode.md)
75. [20261128_0035_github_merge_rule_scope](modules/20261128_0035_github_merge_rule_scope.md)
76. [20261128_0036_reviewed_task_version](modules/20261128_0036_reviewed_task_version.md)
77. [20261202_0036_iteration_closure](modules/20261202_0036_iteration_closure.md)
78. [20261202_0040_release_move_archive](modules/20261202_0040_release_move_archive.md)
79. [20261202_0041_release_deployments](modules/20261202_0041_release_deployments.md)
80. [20261202_0042_assignment_harness_sessions](modules/20261202_0042_assignment_harness_sessions.md)
81. [20261202_0043_run_harness_sessions](modules/20261202_0043_run_harness_sessions.md)
82. [20261202_0045_project_github_repositories](modules/20261202_0045_project_github_repositories.md)
83. [20261202_0046_task_merge_approvals](modules/20261202_0046_task_merge_approvals.md)
84. [20261202_0047_iteration_merge_policy](modules/20261202_0047_iteration_merge_policy.md)
85. [query_limits](modules/query_limits.md)
86. [refusal_next_steps](modules/refusal_next_steps.md)
87. [runtime_telemetry](modules/runtime_telemetry.md)
88. [database_runtime](modules/database_runtime.md)
89. [app_maintenance](modules/app_maintenance.md)
90. [mutation_versions](modules/mutation_versions.md)
91. [schemas_agent_connect](modules/schemas_agent_connect.md)
92. [schemas_agent_planning](modules/schemas_agent_planning.md)
93. [agent_skill_bundle](modules/agent_skill_bundle.md)
94. [agent_team_setup](modules/agent_team_setup.md)
95. [schemas_autonomy](modules/schemas_autonomy.md)
96. [schemas_common](modules/schemas_common.md)
97. [schemas_delivery_dependency](modules/schemas_delivery_dependency.md)
98. [delivery_metrics](modules/delivery_metrics.md)
99. [schemas_execution_usage](modules/schemas_execution_usage.md)
100. [import_review](modules/import_review.md)
101. [schemas_intake](modules/schemas_intake.md)
102. [schemas_label](modules/schemas_label.md)
103. [schemas_maintenance](modules/schemas_maintenance.md)
104. [manual_provenance](modules/manual_provenance.md)
105. [schemas_plan_share](modules/schemas_plan_share.md)
106. [planning_inputs](modules/planning_inputs.md)
107. [schemas_calendar](modules/schemas_calendar.md)
108. [schemas_review_evidence](modules/schemas_review_evidence.md)
109. [schemas_saved_view](modules/schemas_saved_view.md)
110. [schemas_scheduling_rules](modules/schemas_scheduling_rules.md)
111. [schemas_session](modules/schemas_session.md)
112. [snapshot](modules/snapshot.md)
113. [schemas_system_settings](modules/schemas_system_settings.md)
114. [schemas_email_settings](modules/schemas_email_settings.md)
115. [schemas_task_domain](modules/schemas_task_domain.md)
116. [schemas_task_replacement](modules/schemas_task_replacement.md)
117. [task_routing](modules/task_routing.md)
118. [schemas_task_brief](modules/schemas_task_brief.md)
119. [schemas_llm](modules/schemas_llm.md)
120. [schemas_team](modules/schemas_team.md)
121. [schemas_template](modules/schemas_template.md)
122. [schemas_time_entry](modules/schemas_time_entry.md)
123. [time_report](modules/time_report.md)
124. [schemas_work_metrics](modules/schemas_work_metrics.md)
125. [schemas_iteration](modules/schemas_iteration.md)
126. [schemas_project](modules/schemas_project.md)
127. [schemas_release](modules/schemas_release.md)
128. [security](modules/security.md)
129. [server_features](modules/server_features.md)
130. [agent_routing_policy](modules/agent_routing_policy.md)
131. [agent_routing](modules/agent_routing.md)
132. [schemas_routing_calibration](modules/schemas_routing_calibration.md)
133. [schemas_routing_qualification](modules/schemas_routing_qualification.md)
134. [agent_routing_rollout](modules/agent_routing_rollout.md)
135. [agent_skill_bundle_service](modules/agent_skill_bundle_service.md)
136. [routers_agent_connect](modules/routers_agent_connect.md)
137. [agent_team_credentials](modules/agent_team_credentials.md)
138. [bounded_scope_reads](modules/bounded_scope_reads.md)
139. [import_review_service](modules/import_review_service.md)
140. [language_service](modules/language_service.md)
141. [plan_checkpoints](modules/plan_checkpoints.md)
142. [planning_input_context](modules/planning_input_context.md)
143. [planning_issues](modules/planning_issues.md)
144. [scheduling_rules_service](modules/scheduling_rules_service.md)
145. [upgrade_service](modules/upgrade_service.md)
146. [upgrade](modules/upgrade.md)
147. [settings_read](modules/settings_read.md)
148. [routers_scheduling_rules](modules/routers_scheduling_rules.md)
149. [sql_semantics](modules/sql_semantics.md)
150. [exceptions](modules/exceptions.md)
151. [github_links](modules/github_links.md)
152. [schemas_github](modules/schemas_github.md)
153. [text_similarity](modules/text_similarity.md)
154. [time](modules/time.md)
155. [observability](modules/observability.md)
156. [app_database](modules/app_database.md)
157. [models_autonomy](modules/models_autonomy.md)
158. [models_calendar](modules/models_calendar.md)
159. [models_capacity](modules/models_capacity.md)
160. [models_database_migration](modules/models_database_migration.md)
161. [models_delivery_dependency](modules/models_delivery_dependency.md)
162. [models_discussion](modules/models_discussion.md)
163. [models_execution_usage](modules/models_execution_usage.md)
164. [models_external_link](modules/models_external_link.md)
165. [models_github](modules/models_github.md)
166. [models_identity](modules/models_identity.md)
167. [models_iteration](modules/models_iteration.md)
168. [models_label](modules/models_label.md)
169. [models_maintenance](modules/models_maintenance.md)
170. [native_connection](modules/native_connection.md)
171. [models_outbound_webhook](modules/models_outbound_webhook.md)
172. [models_plan_share](modules/models_plan_share.md)
173. [models_release](modules/models_release.md)
174. [models_project](modules/models_project.md)
175. [models_request_source](modules/models_request_source.md)
176. [models_routing_calibration](modules/models_routing_calibration.md)
177. [models_routing_qualification](modules/models_routing_qualification.md)
178. [models_runtime_observation](modules/models_runtime_observation.md)
179. [models_saved_view](modules/models_saved_view.md)
180. [models_system_settings](modules/models_system_settings.md)
181. [models_task](modules/models_task.md)
182. [recovery](modules/recovery.md)
183. [models_task_brief](modules/models_task_brief.md)
184. [task_merge_approval](modules/task_merge_approval.md)
185. [models_task_postponement](modules/models_task_postponement.md)
186. [models_task_replacement](modules/models_task_replacement.md)
187. [task_status_log](modules/task_status_log.md)
188. [team_member](modules/team_member.md)
189. [models_agent](modules/models_agent.md)
190. [delivery_observation](modules/delivery_observation.md)
191. [task_acceptance](modules/task_acceptance.md)
192. [models_template](modules/models_template.md)
193. [models_time_entry](modules/models_time_entry.md)
194. [models_triage](modules/models_triage.md)
195. [user_session](modules/user_session.md)
196. [models___init__](modules/models___init__.md)
197. [catalog](modules/catalog.md)
198. [database_migration_canonical](modules/database_migration_canonical.md)
199. [source](modules/source.md)
200. [transfer](modules/transfer.md)
201. [cli_database_migration](modules/cli_database_migration.md)
202. [database_migration___init__](modules/database_migration___init__.md)
203. [migrations_env](modules/migrations_env.md)
204. [agent_profile_catalog_service](modules/agent_profile_catalog_service.md)
205. [calendar_rules](modules/calendar_rules.md)
206. [calendar_service](modules/calendar_service.md)
207. [calendars](modules/calendars.md)
208. [capacity_adjustments](modules/capacity_adjustments.md)
209. [capacity_service](modules/capacity_service.md)
210. [routers_capacity](modules/routers_capacity.md)
211. [delivery_dependency_service](modules/delivery_dependency_service.md)
212. [delivery_merge_gate](modules/delivery_merge_gate.md)
213. [delivery_metrics_service](modules/delivery_metrics_service.md)
214. [dependency_order](modules/dependency_order.md)
215. [discussion_service](modules/discussion_service.md)
216. [execution_planning_window](modules/execution_planning_window.md)
217. [allocation_removal](modules/allocation_removal.md)
218. [identity_service](modules/identity_service.md)
219. [import_planning_service](modules/import_planning_service.md)
220. [iteration_date_move](modules/iteration_date_move.md)
221. [iteration_service](modules/iteration_service.md)
222. [iterations](modules/iterations.md)
223. [label_service](modules/label_service.md)
224. [labels](modules/labels.md)
225. [manual_provenance_service](modules/manual_provenance_service.md)
226. [native_session_service](modules/native_session_service.md)
227. [release_deployment_service](modules/release_deployment_service.md)
228. [saved_view_service](modules/saved_view_service.md)
229. [session_service](modules/session_service.md)
230. [http_authority](modules/http_authority.md)
231. [routers_identity](modules/routers_identity.md)
232. [saved_views](modules/saved_views.md)
233. [routers_session](modules/routers_session.md)
234. [task_context_revision_service](modules/task_context_revision_service.md)
235. [task_display_state](modules/task_display_state.md)
236. [task_hierarchy_service](modules/task_hierarchy_service.md)
237. [task_postponement_service](modules/task_postponement_service.md)
238. [task_reactivation_service](modules/task_reactivation_service.md)
239. [task_recovery_service](modules/task_recovery_service.md)
240. [task_review_projection](modules/task_review_projection.md)
241. [task_brief_service](modules/task_brief_service.md)
242. [task_domain_service](modules/task_domain_service.md)
243. [task_replacement_service](modules/task_replacement_service.md)
244. [task_root_blocker_service](modules/task_root_blocker_service.md)
245. [task_routing_service](modules/task_routing_service.md)
246. [task_timeline_service](modules/task_timeline_service.md)
247. [team_service](modules/team_service.md)
248. [routers_team](modules/routers_team.md)
249. [assignee_recommendation_service](modules/assignee_recommendation_service.md)
250. [snapshot_service](modules/snapshot_service.md)
251. [plan_share_service](modules/plan_share_service.md)
252. [plan_shares](modules/plan_shares.md)
253. [template_service](modules/template_service.md)
254. [templates](modules/templates.md)
255. [time_entry_service](modules/time_entry_service.md)
256. [time_report_service](modules/time_report_service.md)
257. [services_work_metrics](modules/services_work_metrics.md)
258. [capacity_transfers](modules/capacity_transfers.md)
259. [import_parser](modules/import_parser.md)
260. [url_policy](modules/url_policy.md)
261. [schemas_external_link](modules/schemas_external_link.md)
262. [schemas_outbound_webhook](modules/schemas_outbound_webhook.md)
263. [schemas_request_source](modules/schemas_request_source.md)
264. [review_provenance](modules/review_provenance.md)
265. [system_settings_service](modules/system_settings_service.md)
266. [routers_system_settings](modules/routers_system_settings.md)
267. [email_settings_service](modules/email_settings_service.md)
268. [routers_email_settings](modules/routers_email_settings.md)
269. [notification_service](modules/notification_service.md)
270. [outbound_webhook_service](modules/outbound_webhook_service.md)
271. [worker](modules/worker.md)
272. [outbound_webhooks](modules/outbound_webhooks.md)
273. [external_link_service](modules/external_link_service.md)
274. [github_status_service](modules/github_status_service.md)
275. [github_reconciliation_service](modules/github_reconciliation_service.md)
276. [request_source_service](modules/request_source_service.md)
277. [request_sources](modules/request_sources.md)
278. [project_service](modules/project_service.md)
279. [task_status_service](modules/task_status_service.md)
280. [source_link_policy](modules/source_link_policy.md)
281. [schemas_task](modules/schemas_task.md)
282. [schemas_gantt](modules/schemas_gantt.md)
283. [schemas_task_postponement](modules/schemas_task_postponement.md)
284. [task_detail](modules/task_detail.md)
285. [schemas_triage](modules/schemas_triage.md)
286. [schemas___init__](modules/schemas___init__.md)
287. [schemas_agent](modules/schemas_agent.md)
288. [agent_run_read](modules/agent_run_read.md)
289. [schemas_runtime_observation](modules/schemas_runtime_observation.md)
290. [agent_readiness](modules/agent_readiness.md)
291. [agent_definition_gaps](modules/agent_definition_gaps.md)
292. [llm_service](modules/llm_service.md)
293. [merge_approval_service](modules/merge_approval_service.md)
294. [runtime_observation_service](modules/runtime_observation_service.md)
295. [task_detail_service](modules/task_detail_service.md)
296. [task_import_service](modules/task_import_service.md)
297. [task_service](modules/task_service.md)
298. [export](modules/export.md)
299. [snapshots](modules/snapshots.md)
300. [agent_routing_observability](modules/agent_routing_observability.md)
301. [agent_service](modules/agent_service.md)
302. [iteration_publish](modules/iteration_publish.md)
303. [iteration_dispatch](modules/iteration_dispatch.md)
304. [iteration_release](modules/iteration_release.md)
305. [iteration_review](modules/iteration_review.md)
306. [iteration_supervisor](modules/iteration_supervisor.md)
307. [agent_skill_bundles](modules/agent_skill_bundles.md)
308. [agent_model_catalog_service](modules/agent_model_catalog_service.md)
309. [agent_routing_service](modules/agent_routing_service.md)
310. [agent_team_setup_service](modules/agent_team_setup_service.md)
311. [autonomy_work_package_service](modules/autonomy_work_package_service.md)
312. [backlog_snapshot_service](modules/backlog_snapshot_service.md)
313. [execution_reconciliation](modules/execution_reconciliation.md)
314. [execution_usage_service](modules/execution_usage_service.md)
315. [routers_task_domain](modules/routers_task_domain.md)
316. [delivery_dependencies](modules/delivery_dependencies.md)
317. [routers_discussion](modules/routers_discussion.md)
318. [time_entries](modules/time_entries.md)
319. [agent_run_read_service](modules/agent_run_read_service.md)
320. [github_status_automation_service](modules/github_status_automation_service.md)
321. [hierarchy_repair_service](modules/hierarchy_repair_service.md)
322. [maintenance_window_service](modules/maintenance_window_service.md)
323. [maintenance_windows](modules/maintenance_windows.md)
324. [release_service](modules/release_service.md)
325. [projects](modules/projects.md)
326. [project_github_repository_service](modules/project_github_repository_service.md)
327. [services_review_evidence](modules/services_review_evidence.md)
328. [routing_qualification_key_service](modules/routing_qualification_key_service.md)
329. [routing_calibration_contract_service](modules/routing_calibration_contract_service.md)
330. [scheduler_service](modules/scheduler_service.md)
331. [routers_gantt](modules/routers_gantt.md)
332. [routers_llm](modules/routers_llm.md)
333. [agent_planning_service](modules/agent_planning_service.md)
334. [planning_window_reconciliation](modules/planning_window_reconciliation.md)
335. [retained_planning_output](modules/retained_planning_output.md)
336. [triage_service](modules/triage_service.md)
337. [routers_triage](modules/routers_triage.md)
338. [agent_work_service](modules/agent_work_service.md)
339. [mcp_agent_tools](modules/mcp_agent_tools.md)
340. [mcp_server](modules/mcp_server.md)
341. [routers_agent](modules/routers_agent.md)
342. [routers_agent_planning](modules/routers_agent_planning.md)
343. [agent_catalog](modules/agent_catalog.md)
344. [github_webhook_service](modules/github_webhook_service.md)
345. [routers_github](modules/routers_github.md)
346. [task_bulk_operation_service](modules/task_bulk_operation_service.md)
347. [tasks](modules/tasks.md)
348. [web_intake_service](modules/web_intake_service.md)
349. [routers_intake](modules/routers_intake.md)
350. [app_main](modules/app_main.md)
351. [routers___init__](modules/routers___init__.md)
352. [test_autonomy_foundation](modules/test_autonomy_foundation.md)
353. [test_autonomy_migrations](modules/test_autonomy_migrations.md)
354. [test_server_acceptance](modules/test_server_acceptance.md)
355. [test_acceptance_artifacts](modules/test_acceptance_artifacts.md)
356. [test_work_package_service](modules/test_work_package_service.md)
357. [test_database_configuration](modules/test_database_configuration.md)
358. [test_deployment_topology](modules/test_deployment_topology.md)
359. [test_observability](modules/test_observability.md)
360. [test_postgresql_documentation](modules/test_postgresql_documentation.md)
361. [test_query_boundaries](modules/test_query_boundaries.md)
362. [test_runtime_policy](modules/test_runtime_policy.md)
363. [test_schema_behavior](modules/test_schema_behavior.md)
364. [test_wal_archive_retention](modules/test_wal_archive_retention.md)
365. [test_cutover_evidence](modules/test_cutover_evidence.md)
366. [test_documentation_boundary](modules/test_documentation_boundary.md)
367. [test_postgresql_closeout](modules/test_postgresql_closeout.md)
368. [test_postgresql_transfer](modules/test_postgresql_transfer.md)
369. [test_source_preflight](modules/test_source_preflight.md)
370. [test_transfer_catalog](modules/test_transfer_catalog.md)
371. [postgresql_migrations_env](modules/postgresql_migrations_env.md)
372. [0001_wave0_probe](modules/0001_wave0_probe.md)
373. [test_catalog_effort_migration](modules/test_catalog_effort_migration.md)
374. [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md)
375. [test_initial_schema](modules/test_initial_schema.md)
376. [test_project_github_repositories_migration](modules/test_project_github_repositories_migration.md)
377. [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md)
378. [test_release_deployment_migration](modules/test_release_deployment_migration.md)
379. [test_release_move_archive_migration](modules/test_release_move_archive_migration.md)
380. [test_review_record_kind_migration](modules/test_review_record_kind_migration.md)
381. [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md)
382. [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md)
383. [test_run_harness_session_migration](modules/test_run_harness_session_migration.md)
384. [test_runtime_identity_migration](modules/test_runtime_identity_migration.md)
385. [test_task_postponement_migration](modules/test_task_postponement_migration.md)
386. [test_task_replacement_migration](modules/test_task_replacement_migration.md)
387. [test_task_supersession_migration](modules/test_task_supersession_migration.md)
388. [test_android_cleanup](modules/test_android_cleanup.md)
389. [test_load_seed_postgresql](modules/test_load_seed_postgresql.md)
390. [test_load_tooling](modules/test_load_tooling.md)
391. [test_local_baseline](modules/test_local_baseline.md)
392. [test_routing_evidence](modules/test_routing_evidence.md)
393. [support_database](modules/support_database.md)
394. [database_shards](modules/database_shards.md)
395. [delivery](modules/delivery.md)
396. [factories](modules/factories.md)
397. [faults](modules/faults.md)
398. [iteration_cli_child](modules/iteration_cli_child.md)
399. [legacy_iteration](modules/legacy_iteration.md)
400. [test_allocation_identity](modules/test_allocation_identity.md)
401. [test_annual_calendar_migration](modules/test_annual_calendar_migration.md)
402. [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md)
403. [test_profile_identity](modules/test_profile_identity.md)
404. [merge](modules/merge.md)
405. [runtime_peer](modules/runtime_peer.md)
406. [schema](modules/schema.md)
407. [support___init__](modules/support___init__.md)
408. [conftest](modules/conftest.md)
409. [test_postgresql_concurrency](modules/test_postgresql_concurrency.md)
410. [test_postgresql_migrations](modules/test_postgresql_migrations.md)
411. [test_project_identity](modules/test_project_identity.md)
412. [test_project_identity_scope](modules/test_project_identity_scope.md)
413. [test_populated_history_migration](modules/test_populated_history_migration.md)
414. [test_sqlite_migrations](modules/test_sqlite_migrations.md)
415. [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md)
416. [transactions](modules/transactions.md)
417. [test_agent_blocker_reason](modules/test_agent_blocker_reason.md)
418. [test_agent_key_delivery](modules/test_agent_key_delivery.md)
419. [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md)
420. [test_agent_routing_contract](modules/test_agent_routing_contract.md)
421. [test_agent_routing_data](modules/test_agent_routing_data.md)
422. [test_agent_routing_harness](modules/test_agent_routing_harness.md)
423. [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md)
424. [test_agent_routing_migrations](modules/test_agent_routing_migrations.md)
425. [test_agent_routing_observability](modules/test_agent_routing_observability.md)
426. [test_agent_routing_rollout](modules/test_agent_routing_rollout.md)
427. [test_agent_routing_service](modules/test_agent_routing_service.md)
428. [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md)
429. [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md)
430. [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md)
431. [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md)
432. [test_agent_team_catalog](modules/test_agent_team_catalog.md)
433. [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md)
434. [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md)
435. [test_authority_migrations](modules/test_authority_migrations.md)
436. [test_capacity_contract](modules/test_capacity_contract.md)
437. [test_client_contract](modules/test_client_contract.md)
438. [test_database_harness](modules/test_database_harness.md)
439. [test_delivery_scenarios](modules/test_delivery_scenarios.md)
440. [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md)
441. [test_agent_discovery_report](modules/test_agent_discovery_report.md)
442. [test_agent_team_setup](modules/test_agent_team_setup.md)
443. [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md)
444. [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md)
445. [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md)
446. [test_analytics_scopes](modules/test_analytics_scopes.md)
447. [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md)
448. [test_delivery_dependencies](modules/test_delivery_dependencies.md)
449. [test_dependency_date_cascade](modules/test_dependency_date_cascade.md)
450. [test_deployment_configuration](modules/test_deployment_configuration.md)
451. [test_deployment_record](modules/test_deployment_record.md)
452. [test_effective_deferral](modules/test_effective_deferral.md)
453. [test_execution_usage](modules/test_execution_usage.md)
454. [test_execution_working_dates](modules/test_execution_working_dates.md)
455. [test_gantt_iteration_project](modules/test_gantt_iteration_project.md)
456. [test_github_reconciliation](modules/test_github_reconciliation.md)
457. [test_github_closure_concurrency](modules/test_github_closure_concurrency.md)
458. [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md)
459. [test_github_release_publication](modules/test_github_release_publication.md)
460. [test_harness_session_metadata](modules/test_harness_session_metadata.md)
461. [test_intake_source_link](modules/test_intake_source_link.md)
462. [test_iteration_hooks](modules/test_iteration_hooks.md)
463. [test_iteration_profiles](modules/test_iteration_profiles.md)
464. [test_iteration_publish](modules/test_iteration_publish.md)
465. [test_iteration_release](modules/test_iteration_release.md)
466. [test_iteration_review](modules/test_iteration_review.md)
467. [test_iteration_supervisor](modules/test_iteration_supervisor.md)
468. [test_iteration_supervisor_prerequisites](modules/test_iteration_supervisor_prerequisites.md)
469. [test_iteration_watch](modules/test_iteration_watch.md)
470. [test_managed_authority](modules/test_managed_authority.md)
471. [test_allocation_recovery](modules/test_allocation_recovery.md)
472. [test_assignment_paging](modules/test_assignment_paging.md)
473. [test_bounded_task_policy](modules/test_bounded_task_policy.md)
474. [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md)
475. [test_identity_lifecycle](modules/test_identity_lifecycle.md)
476. [test_managed_worker_discovery](modules/test_managed_worker_discovery.md)
477. [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md)
478. [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md)
479. [test_metric_matches](modules/test_metric_matches.md)
480. [test_mobile_contract](modules/test_mobile_contract.md)
481. [test_mutation_versions](modules/test_mutation_versions.md)
482. [test_native_connections](modules/test_native_connections.md)
483. [test_observer_sessions](modules/test_observer_sessions.md)
484. [test_agdash_link_provider](modules/test_agdash_link_provider.md)
485. [test_owner_override_acceptance](modules/test_owner_override_acceptance.md)
486. [test_person_assignment_reads](modules/test_person_assignment_reads.md)
487. [test_person_run_reads](modules/test_person_run_reads.md)
488. [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md)
489. [test_plan_checkpoints](modules/test_plan_checkpoints.md)
490. [test_plan_import_dry_run](modules/test_plan_import_dry_run.md)
491. [test_plan_shares](modules/test_plan_shares.md)
492. [test_planning_input_context](modules/test_planning_input_context.md)
493. [test_planning_issues](modules/test_planning_issues.md)
494. [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md)
495. [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md)
496. [test_postponement_agent_tools](modules/test_postponement_agent_tools.md)
497. [test_process_roles](modules/test_process_roles.md)
498. [test_profile_capacity](modules/test_profile_capacity.md)
499. [test_agent_definition_gaps](modules/test_agent_definition_gaps.md)
500. [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md)
501. [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md)
502. [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md)
503. [test_project_review_policy](modules/test_project_review_policy.md)
504. [test_project_working_timezone](modules/test_project_working_timezone.md)
505. [test_readiness_detail](modules/test_readiness_detail.md)
506. [test_record_release_deployment](modules/test_record_release_deployment.md)
507. [test_refusal_next_steps](modules/test_refusal_next_steps.md)
508. [test_rehearsal_ownership](modules/test_rehearsal_ownership.md)
509. [test_release_deployments](modules/test_release_deployments.md)
510. [test_release_move_archive](modules/test_release_move_archive.md)
511. [test_review_harness_sessions](modules/test_review_harness_sessions.md)
512. [test_role_guidance_walkthrough](modules/test_role_guidance_walkthrough.md)
513. [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md)
514. [test_routing_qualification_keys](modules/test_routing_qualification_keys.md)
515. [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md)
516. [test_run_harness_sessions](modules/test_run_harness_sessions.md)
517. [test_runner_lifecycle](modules/test_runner_lifecycle.md)
518. [test_runtime_boundaries](modules/test_runtime_boundaries.md)
519. [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md)
520. [test_runtime_observations](modules/test_runtime_observations.md)
521. [test_saved_dependency_order](modules/test_saved_dependency_order.md)
522. [test_saved_view_service](modules/test_saved_view_service.md)
523. [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md)
524. [test_iteration_dispatch](modules/test_iteration_dispatch.md)
525. [test_iteration_dispatch_merge_prerequisites](modules/test_iteration_dispatch_merge_prerequisites.md)
526. [test_maintenance_window](modules/test_maintenance_window.md)
527. [test_schedule_refusal_explanation](modules/test_schedule_refusal_explanation.md)
528. [test_scheduler_dependencies](modules/test_scheduler_dependencies.md)
529. [test_schedule_working_date](modules/test_schedule_working_date.md)
530. [test_scheduler_free_days](modules/test_scheduler_free_days.md)
531. [test_server_features](modules/test_server_features.md)
532. [test_settings_read_access](modules/test_settings_read_access.md)
533. [test_shared_member_revisions](modules/test_shared_member_revisions.md)
534. [test_shared_profile_revisions](modules/test_shared_profile_revisions.md)
535. [test_strict_caller_matrix](modules/test_strict_caller_matrix.md)
536. [test_task_domain](modules/test_task_domain.md)
537. [test_acceptance_attribution](modules/test_acceptance_attribution.md)
538. [test_delivery_metrics](modules/test_delivery_metrics.md)
539. [test_human_work_queries](modules/test_human_work_queries.md)
540. [test_task_discussion](modules/test_task_discussion.md)
541. [test_task_domain_integrity](modules/test_task_domain_integrity.md)
542. [test_task_domain_migrations](modules/test_task_domain_migrations.md)
543. [test_task_pagination](modules/test_task_pagination.md)
544. [test_task_postponement](modules/test_task_postponement.md)
545. [test_planning_read_models](modules/test_planning_read_models.md)
546. [test_task_reactivation](modules/test_task_reactivation.md)
547. [test_task_root_blocker](modules/test_task_root_blocker.md)
548. [test_task_routing_consistency](modules/test_task_routing_consistency.md)
549. [test_task_supersession](modules/test_task_supersession.md)
550. [test_team_member_agent_connected](modules/test_team_member_agent_connected.md)
551. [test_task_assignee_kind](modules/test_task_assignee_kind.md)
552. [test_team_pm_dispatch](modules/test_team_pm_dispatch.md)
553. [test_review_provenance](modules/test_review_provenance.md)
554. [test_capacity_adjustments](modules/test_capacity_adjustments.md)
555. [test_capacity_transfers](modules/test_capacity_transfers.md)
556. [test_current_workload_transport](modules/test_current_workload_transport.md)
557. [test_iteration_date_move](modules/test_iteration_date_move.md)
558. [test_iteration_closure](modules/test_iteration_closure.md)
559. [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
560. [test_routing_preview_focus](modules/test_routing_preview_focus.md)
561. [test_routing_preview_size](modules/test_routing_preview_size.md)
562. [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md)
563. [test_team_pm_recovery](modules/test_team_pm_recovery.md)
564. [test_execution_reconciliation](modules/test_execution_reconciliation.md)
565. [test_release_disconnected_work](modules/test_release_disconnected_work.md)
566. [test_review_provenance_transports](modules/test_review_provenance_transports.md)
567. [test_delivery_merge_gate](modules/test_delivery_merge_gate.md)
568. [test_execution_planning_window](modules/test_execution_planning_window.md)
569. [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md)
570. [test_manual_provenance_record](modules/test_manual_provenance_record.md)
571. [test_manual_review_provenance](modules/test_manual_review_provenance.md)
572. [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md)
573. [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md)
574. [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md)
575. [test_release_review_verdicts](modules/test_release_review_verdicts.md)
576. [test_shadow_review_independence](modules/test_shadow_review_independence.md)
577. [test_strict_delivery_evidence](modules/test_strict_delivery_evidence.md)
578. [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md)
579. [test_task_replacement](modules/test_task_replacement.md)
580. [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md)
581. [test_team_topology_read](modules/test_team_topology_read.md)
582. [test_terminal_task_states](modules/test_terminal_task_states.md)
583. [test_time_entries](modules/test_time_entries.md)
584. [test_time_reports](modules/test_time_reports.md)
585. [test_unscheduled_tasks](modules/test_unscheduled_tasks.md)
586. [test_unused_allocation](modules/test_unused_allocation.md)
587. [test_verification_preview_history](modules/test_verification_preview_history.md)
588. [test_verifier_presence](modules/test_verifier_presence.md)
589. [test_work_correctness](modules/test_work_correctness.md)
590. [test_work_delivery_links](modules/test_work_delivery_links.md)
591. [test_workflow_vocabulary](modules/test_workflow_vocabulary.md)
592. [role_lifecycle_example](modules/role_lifecycle_example.md)
593. [single-page-toolbar](modules/single-page-toolbar.md)
594. [eslint.config](modules/eslint.config.md)
595. [check-bundle-budget](modules/check-bundle-budget.md)
596. [check-query-feedback](modules/check-query-feedback.md)
597. [check-tailwind-classes](modules/check-tailwind-classes.md)
598. [check-task-selection-layout](modules/check-task-selection-layout.md)
599. [find-unread-i18n-keys](modules/find-unread-i18n-keys.md)
600. [find-unused-exports](modules/find-unused-exports.md)
601. [adminUnlockOwnership.test](modules/adminUnlockOwnership.test.md)
602. [Checkbox](modules/Checkbox.md)
603. [CollapsibleSection](modules/CollapsibleSection.md)
604. [DisabledReason](modules/DisabledReason.md)
605. [Input](modules/Input.md)
606. [Input.test](modules/Input.test.md)
607. [Select](modules/Select.md)
608. [Textarea](modules/Textarea.md)
609. [buttonStyles](modules/buttonStyles.md)
610. [Button](modules/Button.md)
611. [AdminUnlockButton](modules/AdminUnlockButton.md)
612. [Button.test](modules/Button.test.md)
613. [ButtonLink](modules/ButtonLink.md)
614. [ButtonLink.test](modules/ButtonLink.test.md)
615. [dialogLayer](modules/dialogLayer.md)
616. [FullscreenWorkspace](modules/FullscreenWorkspace.md)
617. [Modal](modules/Modal.md)
618. [ConfirmDialog](modules/ConfirmDialog.md)
619. [formControlLabels.test](modules/formControlLabels.test.md)
620. [iconButtonTooltips.test](modules/iconButtonTooltips.test.md)
621. [leaveGuardBypass](modules/leaveGuardBypass.md)
622. [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md)
623. [useConfirmDialog](modules/useConfirmDialog.md)
624. [LiveWindowStatus](modules/LiveWindowStatus.md)
625. [WorkFreshness](modules/WorkFreshness.md)
626. [toast](modules/toast.md)
627. [ToastProvider](modules/ToastProvider.md)
628. [ToastProvider.test](modules/ToastProvider.test.md)
629. [unscheduledReason](modules/unscheduledReason.md)
630. [UnscheduledTasks](modules/UnscheduledTasks.md)
631. [AnnualCalendarFields](modules/AnnualCalendarFields.md)
632. [LabelChip](modules/LabelChip.md)
633. [BrandMark](modules/BrandMark.md)
634. [ScopePicker](modules/ScopePicker.md)
635. [commandMenuEvents](modules/commandMenuEvents.md)
636. [setupGuideEvents](modules/setupGuideEvents.md)
637. [ProjectIterationsTab](modules/ProjectIterationsTab.md)
638. [projectPortfolio](modules/projectPortfolio.md)
639. [AccessKeysSummary](modules/AccessKeysSummary.md)
640. [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md)
641. [ConstraintsPanel](modules/ConstraintsPanel.md)
642. [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md)
643. [SettingsUnsavedBar](modules/SettingsUnsavedBar.md)
644. [WithheldValuesNote](modules/WithheldValuesNote.md)
645. [protectedQueryKeys](modules/protectedQueryKeys.md)
646. [settingsFieldLabels](modules/settingsFieldLabels.md)
647. [sharedUnlock](modules/sharedUnlock.md)
648. [ReadOnlyFieldset](modules/ReadOnlyFieldset.md)
649. [AssigneeSelect](modules/AssigneeSelect.md)
650. [claimTime](modules/claimTime.md)
651. [RefusalNextStepNote](modules/RefusalNextStepNote.md)
652. [SortableTaskItem](modules/SortableTaskItem.md)
653. [TaskCreateSections](modules/TaskCreateSections.md)
654. [TaskViewOptions](modules/TaskViewOptions.md)
655. [taskDraftStorage](modules/taskDraftStorage.md)
656. [taskDraftStorage.test](modules/taskDraftStorage.test.md)
657. [taskRowValues](modules/taskRowValues.md)
658. [taskViewSession](modules/taskViewSession.md)
659. [useDraftDismissal](modules/useDraftDismissal.md)
660. [DraftDismissalDialog](modules/DraftDismissalDialog.md)
661. [useDraftDismissal.test](modules/useDraftDismissal.test.md)
662. [useTaskSelection](modules/useTaskSelection.md)
663. [AuditedChangeDialog](modules/AuditedChangeDialog.md)
664. [ConnectionState](modules/ConnectionState.md)
665. [auditedChange](modules/auditedChange.md)
666. [FilterBar](modules/FilterBar.md)
667. [InlineEmptyState](modules/InlineEmptyState.md)
668. [MasterProgress](modules/MasterProgress.md)
669. [MasterProgress.test](modules/MasterProgress.test.md)
670. [OverflowMenu](modules/OverflowMenu.md)
671. [PageLayout](modules/PageLayout.md)
672. [PageToolbar.layout.test](modules/PageToolbar.layout.test.md)
673. [PageToolbar](modules/PageToolbar.md)
674. [PageToolbar.test](modules/PageToolbar.test.md)
675. [SectionCard](modules/SectionCard.md)
676. [SegmentedControl](modules/SegmentedControl.md)
677. [Select.test](modules/Select.test.md)
678. [SlideOverDrawer](modules/SlideOverDrawer.md)
679. [StickyRail](modules/StickyRail.md)
680. [ViewSwitch](modules/ViewSwitch.md)
681. [index](modules/index.md)
682. [tone](modules/tone.md)
683. [projectStatusStyles](modules/projectStatusStyles.md)
684. [projectStatusStyles.test](modules/projectStatusStyles.test.md)
685. [Pill](modules/Pill.md)
686. [StatusSegmentStrip](modules/StatusSegmentStrip.md)
687. [tone.test](modules/tone.test.md)
688. [agentDispatch](modules/agentDispatch.md)
689. [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md)
690. [connectAgent](modules/connectAgent.md)
691. [directoryModel](modules/directoryModel.md)
692. [connectAgent.test](modules/connectAgent.test.md)
693. [manifestLocations](modules/manifestLocations.md)
694. [manifestLocations.test](modules/manifestLocations.test.md)
695. [agentTeamSetup_masters](modules/agentTeamSetup_masters.md)
696. [AgentTeamStepList](modules/AgentTeamStepList.md)
697. [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md)
698. [runtimeOfMember.test](modules/runtimeOfMember.test.md)
699. [statusScopes](modules/statusScopes.md)
700. [statusScopes.test](modules/statusScopes.test.md)
701. [firstRunSteps](modules/firstRunSteps.md)
702. [getStartedVisibility](modules/getStartedVisibility.md)
703. [sampleProject.fixture](modules/sampleProject.fixture.md)
704. [sampleProjectStore](modules/sampleProjectStore.md)
705. [setupReturn](modules/setupReturn.md)
706. [accountMenuRow](modules/accountMenuRow.md)
707. [credentialRemount](modules/credentialRemount.md)
708. [identityContext](modules/identityContext.md)
709. [useProjectEditAccess](modules/useProjectEditAccess.md)
710. [mutationFeedback](modules/mutationFeedback.md)
711. [overviewTaskThread](modules/overviewTaskThread.md)
712. [planningMasters_masters](modules/planningMasters_masters.md)
713. [planningMasters_masters.test](modules/planningMasters_masters.test.md)
714. [planningReturn](modules/planningReturn.md)
715. [planCheckpoints](modules/planCheckpoints.md)
716. [planCheckpoints.test](modules/planCheckpoints.test.md)
717. [planningTaskIssues](modules/planningTaskIssues.md)
718. [atRiskReasons](modules/atRiskReasons.md)
719. [AtRiskTaskReasons](modules/AtRiskTaskReasons.md)
720. [planningTaskIssues.test](modules/planningTaskIssues.test.md)
721. [scheduleEvidence](modules/scheduleEvidence.md)
722. [useIterationPanels](modules/useIterationPanels.md)
723. [scopeStore](modules/scopeStore.md)
724. [taskTransitions](modules/taskTransitions.md)
725. [taskTransitions.test](modules/taskTransitions.test.md)
726. [useLiveWindow](modules/useLiveWindow.md)
727. [workQueryFreshness](modules/workQueryFreshness.md)
728. [WorkRefreshStatus](modules/WorkRefreshStatus.md)
729. [workQueryFreshness.test](modules/workQueryFreshness.test.md)
730. [adminView](modules/adminView.md)
731. [agentTeamSetup.ru](modules/agentTeamSetup.ru.md)
732. [emptyStates](modules/emptyStates.md)
733. [emptyStates.test](modules/emptyStates.test.md)
734. [firstRun](modules/firstRun.md)
735. [landing.en](modules/landing.en.md)
736. [landing.ru](modules/landing.ru.md)
737. [literals.ru](modules/literals.ru.md)
738. [pagination](modules/pagination.md)
739. [plan.ru](modules/plan.ru.md)
740. [planSchedule](modules/planSchedule.md)
741. [planWork](modules/planWork.md)
742. [planningInputMessages](modules/planningInputMessages.md)
743. [surfaces.ru](modules/surfaces.ru.md)
744. [teamwork.en](modules/teamwork.en.md)
745. [teamwork.ru](modules/teamwork.ru.md)
746. [timeEntries](modules/timeEntries.md)
747. [resources.en](modules/resources.en.md)
748. [agentDispatch.test](modules/agentDispatch.test.md)
749. [englishNames.test](modules/englishNames.test.md)
750. [i18n](modules/i18n.md)
751. [settingsFieldLabels.test](modules/settingsFieldLabels.test.md)
752. [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md)
753. [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md)
754. [triageUtils](modules/triageUtils.md)
755. [StatusPill](modules/StatusPill.md)
756. [TriageToolbar](modules/TriageToolbar.md)
757. [dateLocale](modules/dateLocale.md)
758. [InteractiveCalendar](modules/InteractiveCalendar.md)
759. [formatsAndWording.test](modules/formatsAndWording.test.md)
760. [planWork.test](modules/planWork.test.md)
761. [resources.ru](modules/resources.ru.md)
762. [directoryModel.test](modules/directoryModel.test.md)
763. [i18n.test](modules/i18n.test.md)
764. [russianNames.test](modules/russianNames.test.md)
765. [schedulingDisplay](modules/schedulingDisplay.md)
766. [seedDisplay](modules/seedDisplay.md)
767. [SavedViewsControl](modules/SavedViewsControl.md)
768. [seedDisplay.test](modules/seedDisplay.test.md)
769. [workflowVocabulary.test](modules/workflowVocabulary.test.md)
770. [destinations](modules/destinations.md)
771. [legacyPaths](modules/legacyPaths.md)
772. [LegacyRedirect](modules/LegacyRedirect.md)
773. [CalendarRedirect.test](modules/CalendarRedirect.test.md)
774. [LegacyRedirect.test](modules/LegacyRedirect.test.md)
775. [legacyPaths.check.test](modules/legacyPaths.check.test.md)
776. [routeModules](modules/routeModules.md)
777. [DocumentMetadata](modules/DocumentMetadata.md)
778. [destinations.test](modules/destinations.test.md)
779. [helpContexts](modules/helpContexts.md)
780. [helpContexts.test](modules/helpContexts.test.md)
781. [scopeParams](modules/scopeParams.md)
782. [namedIteration](modules/namedIteration.md)
783. [namedIteration.test](modules/namedIteration.test.md)
784. [workScope](modules/workScope.md)
785. [useScopeLink](modules/useScopeLink.md)
786. [Breadcrumbs](modules/Breadcrumbs.md)
787. [RouteErrorBoundary](modules/RouteErrorBoundary.md)
788. [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md)
789. [PlanReturnBar](modules/PlanReturnBar.md)
790. [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md)
791. [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md)
792. [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md)
793. [SetupReturnBar](modules/SetupReturnBar.md)
794. [useScopeLink.test](modules/useScopeLink.test.md)
795. [workScope.test](modules/workScope.test.md)
796. [scopeParams.check.test](modules/scopeParams.check.test.md)
797. [workspaces](modules/workspaces.md)
798. [workspaces.test](modules/workspaces.test.md)
799. [LandingPage](modules/LandingPage.md)
800. [NotFoundPage](modules/NotFoundPage.md)
801. [healthService](modules/healthService.md)
802. [SystemHealthPanel](modules/SystemHealthPanel.md)
803. [iterationStore](modules/iterationStore.md)
804. [iterationStore.test](modules/iterationStore.test.md)
805. [themeStore](modules/themeStore.md)
806. [BareLayout](modules/BareLayout.md)
807. [colorRoles.test](modules/colorRoles.test.md)
808. [planning-masters.test](modules/planning-masters.test.md)
809. [accessibilityInvariants](modules/accessibilityInvariants.md)
810. [modelAwareRouting](modules/modelAwareRouting.md)
811. [taskDetail](modules/taskDetail.md)
812. [lintRules.test](modules/lintRules.test.md)
813. [pageChrome](modules/pageChrome.md)
814. [renderWithProviders](modules/renderWithProviders.md)
815. [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md)
816. [UnscheduledTasks.test](modules/UnscheduledTasks.test.md)
817. [BareLayout.test](modules/BareLayout.test.md)
818. [PlanReturnBar.test](modules/PlanReturnBar.test.md)
819. [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md)
820. [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md)
821. [FilterBar.test](modules/FilterBar.test.md)
822. [OverflowMenu.test](modules/OverflowMenu.test.md)
823. [PageLayout.test](modules/PageLayout.test.md)
824. [ViewSwitch.test](modules/ViewSwitch.test.md)
825. [LandingPage.test](modules/LandingPage.test.md)
826. [renderWithProviders.test](modules/renderWithProviders.test.md)
827. [routeRegistry](modules/routeRegistry.md)
828. [setup](modules/setup.md)
829. [types_agent](modules/types_agent.md)
830. [analyticsScope](modules/analyticsScope.md)
831. [types_calendar](modules/types_calendar.md)
832. [deliveryMetrics](modules/deliveryMetrics.md)
833. [emailSettings](modules/emailSettings.md)
834. [executionUsage](modules/executionUsage.md)
835. [types_gantt](modules/types_gantt.md)
836. [types_github](modules/types_github.md)
837. [types_iteration](modules/types_iteration.md)
838. [types_label](modules/types_label.md)
839. [outboundWebhook](modules/outboundWebhook.md)
840. [types_project](modules/types_project.md)
841. [types_release](modules/types_release.md)
842. [requestSource](modules/requestSource.md)
843. [savedView](modules/savedView.md)
844. [schedulingRules](modules/schedulingRules.md)
845. [EffortModifierCard](modules/EffortModifierCard.md)
846. [EffortModifierCard.test](modules/EffortModifierCard.test.md)
847. [SchedulingPassCard](modules/SchedulingPassCard.md)
848. [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md)
849. [systemSettings](modules/systemSettings.md)
850. [types_task](modules/types_task.md)
851. [types_team](modules/types_team.md)
852. [types_template](modules/types_template.md)
853. [types_triage](modules/types_triage.md)
854. [workMetrics](modules/workMetrics.md)
855. [agentAccess](modules/agentAccess.md)
856. [useAgentAccess](modules/useAgentAccess.md)
857. [apiError](modules/apiError.md)
858. [QueryState](modules/QueryState.md)
859. [taskEditorContract](modules/taskEditorContract.md)
860. [TaskBriefEditor](modules/TaskBriefEditor.md)
861. [TaskBriefEditor.test](modules/TaskBriefEditor.test.md)
862. [TriageDraftPreview](modules/TriageDraftPreview.md)
863. [MutationSuccessFeedback](modules/MutationSuccessFeedback.md)
864. [mutationFeedback.test](modules/mutationFeedback.test.md)
865. [adminAccess](modules/adminAccess.md)
866. [OperatorIdentityNotice](modules/OperatorIdentityNotice.md)
867. [useAdminAccess](modules/useAdminAccess.md)
868. [useAdminView](modules/useAdminView.md)
869. [AdminViewIndicator](modules/AdminViewIndicator.md)
870. [AdminViewIndicator.test](modules/AdminViewIndicator.test.md)
871. [useAdminView.test](modules/useAdminView.test.md)
872. [api](modules/api.md)
873. [identityService](modules/identityService.md)
874. [NativeConnectionPage](modules/NativeConnectionPage.md)
875. [NativeConnectionPage.test](modules/NativeConnectionPage.test.md)
876. [adminAccessService](modules/adminAccessService.md)
877. [AdminAccessPanel](modules/AdminAccessPanel.md)
878. [useAdminUnlock](modules/useAdminUnlock.md)
879. [AdminLockedSurface](modules/AdminLockedSurface.md)
880. [AdminLockedSurface.test](modules/AdminLockedSurface.test.md)
881. [AdminAccessGate](modules/AdminAccessGate.md)
882. [AdminAccessGate.test](modules/AdminAccessGate.test.md)
883. [agentService](modules/agentService.md)
884. [useAgentTeamReadiness](modules/useAgentTeamReadiness.md)
885. [useWaitingAgents](modules/useWaitingAgents.md)
886. [agentService.test](modules/agentService.test.md)
887. [deliveryMetricsService](modules/deliveryMetricsService.md)
888. [discussionService](modules/discussionService.md)
889. [emailSettingsService](modules/emailSettingsService.md)
890. [executionUsageService](modules/executionUsageService.md)
891. [ganttService](modules/ganttService.md)
892. [githubService](modules/githubService.md)
893. [labelService](modules/labelService.md)
894. [LabelSelector](modules/LabelSelector.md)
895. [outboundWebhookService](modules/outboundWebhookService.md)
896. [planShareService](modules/planShareService.md)
897. [planningInputService](modules/planningInputService.md)
898. [usePlanningObservation](modules/usePlanningObservation.md)
899. [PlanningInputBoundary](modules/PlanningInputBoundary.md)
900. [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md)
901. [calendarService](modules/calendarService.md)
902. [WorkCalendarSettings](modules/WorkCalendarSettings.md)
903. [InteractiveCalendar.test](modules/InteractiveCalendar.test.md)
904. [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md)
905. [PersonCapacity](modules/PersonCapacity.md)
906. [PersonCapacity.test](modules/PersonCapacity.test.md)
907. [exportService](modules/exportService.md)
908. [IterationImportDialog](modules/IterationImportDialog.md)
909. [iterationService](modules/iterationService.md)
910. [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md)
911. [planProgress.test](modules/planProgress.test.md)
912. [planningNavigationInvalidation](modules/planningNavigationInvalidation.md)
913. [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md)
914. [useWorkScope](modules/useWorkScope.md)
915. [useAnalyticsScope](modules/useAnalyticsScope.md)
916. [useWorkScope.test](modules/useWorkScope.test.md)
917. [workspaceQueryPolicy](modules/workspaceQueryPolicy.md)
918. [IdentityProvider](modules/IdentityProvider.md)
919. [AdminAccessPanel.test](modules/AdminAccessPanel.test.md)
920. [useLiveWindow.test](modules/useLiveWindow.test.md)
921. [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md)
922. [planningInputService.test](modules/planningInputService.test.md)
923. [projectService](modules/projectService.md)
924. [AddMilestoneModal](modules/AddMilestoneModal.md)
925. [SetDatesPopover](modules/SetDatesPopover.md)
926. [GitHubSettingsPanel](modules/GitHubSettingsPanel.md)
927. [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md)
928. [CreateProjectModal](modules/CreateProjectModal.md)
929. [FirstRunLanding](modules/FirstRunLanding.md)
930. [useFirstRunProgress](modules/useFirstRunProgress.md)
931. [useGetStarted](modules/useGetStarted.md)
932. [useNextSetupAction](modules/useNextSetupAction.md)
933. [NextStepEmptyState](modules/NextStepEmptyState.md)
934. [NextStepEmptyState.test](modules/NextStepEmptyState.test.md)
935. [releaseService](modules/releaseService.md)
936. [ReleaseArchiveForm](modules/ReleaseArchiveForm.md)
937. [ReleaseMoveForm](modules/ReleaseMoveForm.md)
938. [requestSourceService](modules/requestSourceService.md)
939. [savedViewService](modules/savedViewService.md)
940. [schedulingRulesService](modules/schedulingRulesService.md)
941. [sessionService](modules/sessionService.md)
942. [snapshotService](modules/snapshotService.md)
943. [snapshotVersions.test](modules/snapshotVersions.test.md)
944. [systemSettingsService](modules/systemSettingsService.md)
945. [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md)
946. [SystemLanguageProvider](modules/SystemLanguageProvider.md)
947. [taskService](modules/taskService.md)
948. [DeliveryDependencies](modules/DeliveryDependencies.md)
949. [DeliveryDependencies.test](modules/DeliveryDependencies.test.md)
950. [ImportTasksModal](modules/ImportTasksModal.md)
951. [MetricCount](modules/MetricCount.md)
952. [TaskContextSummary](modules/TaskContextSummary.md)
953. [TaskDependencySelector](modules/TaskDependencySelector.md)
954. [TaskMergeDialog](modules/TaskMergeDialog.md)
955. [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md)
956. [TaskPostponeForm](modules/TaskPostponeForm.md)
957. [TaskRecordProvenance](modules/TaskRecordProvenance.md)
958. [TaskTextEditorModal](modules/TaskTextEditorModal.md)
959. [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md)
960. [taskEditorSnapshot](modules/taskEditorSnapshot.md)
961. [useAgentRowFacts](modules/useAgentRowFacts.md)
962. [useTaskReviewer](modules/useTaskReviewer.md)
963. [TaskReviewer](modules/TaskReviewer.md)
964. [TriageActionModal](modules/TriageActionModal.md)
965. [overviewBacklog](modules/overviewBacklog.md)
966. [taskDependencyVersions.test](modules/taskDependencyVersions.test.md)
967. [teamService](modules/teamService.md)
968. [TeamForm](modules/TeamForm.md)
969. [TeamForm.test](modules/TeamForm.test.md)
970. [capacityMutations](modules/capacityMutations.md)
971. [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md)
972. [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md)
973. [GanttBarInputs](modules/GanttBarInputs.md)
974. [AssigneePicker](modules/AssigneePicker.md)
975. [useTaskRowEdits](modules/useTaskRowEdits.md)
976. [useIterationRowData](modules/useIterationRowData.md)
977. [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md)
978. [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md)
979. [ImportTeamModal](modules/ImportTeamModal.md)
980. [ImportTeamModal.test](modules/ImportTeamModal.test.md)
981. [VacationCsvImport](modules/VacationCsvImport.md)
982. [sampleProject](modules/sampleProject.md)
983. [SampleProjectAction](modules/SampleProjectAction.md)
984. [LocalProfilePicker](modules/LocalProfilePicker.md)
985. [GetStartedPanel](modules/GetStartedPanel.md)
986. [AccountMenu](modules/AccountMenu.md)
987. [UserSessionBadge](modules/UserSessionBadge.md)
988. [UserSessionBadge.test](modules/UserSessionBadge.test.md)
989. [IdentityProvider.test](modules/IdentityProvider.test.md)
990. [assignmentOptions](modules/assignmentOptions.md)
991. [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md)
992. [templateService](modules/templateService.md)
993. [TemplateLabelSettings](modules/TemplateLabelSettings.md)
994. [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md)
995. [timeEntryService](modules/timeEntryService.md)
996. [useTimeEntries](modules/useTimeEntries.md)
997. [timeEntryService.test](modules/timeEntryService.test.md)
998. [triageService](modules/triageService.md)
999. [AppSidebar](modules/AppSidebar.md)
1000. [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md)
1001. [AppSidebar.test](modules/AppSidebar.test.md)
1002. [QuickCapture](modules/QuickCapture.md)
1003. [QuickCapture.test](modules/QuickCapture.test.md)
1004. [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md)
1005. [usePlanningReadiness](modules/usePlanningReadiness.md)
1006. [usePlanningReadiness.test](modules/usePlanningReadiness.test.md)
1007. [planningScope.test](modules/planningScope.test.md)
1008. [workspaceApi](modules/workspaceApi.md)
1009. [pageChrome.test](modules/pageChrome.test.md)
1010. [apiError.routing.test](modules/apiError.routing.test.md)
1011. [copyText](modules/copyText.md)
1012. [CopyableBlock](modules/CopyableBlock.md)
1013. [copyText.test](modules/copyText.test.md)
1014. [focusLifecycle](modules/focusLifecycle.md)
1015. [focusLifecycle.test](modules/focusLifecycle.test.md)
1016. [formatDate](modules/formatDate.md)
1017. [DeliveryAnalytics](modules/DeliveryAnalytics.md)
1018. [ExecutionUsagePanel](modules/ExecutionUsagePanel.md)
1019. [VacationManager](modules/VacationManager.md)
1020. [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md)
1021. [IterationForm](modules/IterationForm.md)
1022. [IterationEditorDrawer](modules/IterationEditorDrawer.md)
1023. [IterationForm.test](modules/IterationForm.test.md)
1024. [ScopeBar](modules/ScopeBar.md)
1025. [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md)
1026. [ScopeBar.test](modules/ScopeBar.test.md)
1027. [NotificationsPanel](modules/NotificationsPanel.md)
1028. [CapacityIssueList](modules/CapacityIssueList.md)
1029. [CapacityIssueList.test](modules/CapacityIssueList.test.md)
1030. [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md)
1031. [PlanShareSection](modules/PlanShareSection.md)
1032. [PlanReviewSection](modules/PlanReviewSection.md)
1033. [PlanShareSection.test](modules/PlanShareSection.test.md)
1034. [ProjectIterationsSection](modules/ProjectIterationsSection.md)
1035. [ReleaseDeploymentHistory](modules/ReleaseDeploymentHistory.md)
1036. [ConnectedReadersPanel](modules/ConnectedReadersPanel.md)
1037. [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md)
1038. [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md)
1039. [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md)
1040. [TaskDiscussion](modules/TaskDiscussion.md)
1041. [TaskDiscussion.test](modules/TaskDiscussion.test.md)
1042. [TaskPostponementPanel](modules/TaskPostponementPanel.md)
1043. [TaskReviewHistory](modules/TaskReviewHistory.md)
1044. [TaskReviewHistory.test](modules/TaskReviewHistory.test.md)
1045. [TimeEntriesPanel](modules/TimeEntriesPanel.md)
1046. [TimeEntriesReport](modules/TimeEntriesReport.md)
1047. [TimeEntriesReport.test](modules/TimeEntriesReport.test.md)
1048. [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md)
1049. [ModelCatalog](modules/ModelCatalog.md)
1050. [ModelBindings](modules/ModelBindings.md)
1051. [RuntimeIdentity](modules/RuntimeIdentity.md)
1052. [AgentManifestWorkflow](modules/AgentManifestWorkflow.md)
1053. [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md)
1054. [ConnectionSteps](modules/ConnectionSteps.md)
1055. [ConnectionSteps.test](modules/ConnectionSteps.test.md)
1056. [TeamProfileManager](modules/TeamProfileManager.md)
1057. [TeamDirectory](modules/TeamDirectory.md)
1058. [TeamProfileManager.test](modules/TeamProfileManager.test.md)
1059. [TriageRow](modules/TriageRow.md)
1060. [TriageList](modules/TriageList.md)
1061. [TriageList.test](modules/TriageList.test.md)
1062. [TriageSuggestions](modules/TriageSuggestions.md)
1063. [planEvidence](modules/planEvidence.md)
1064. [PlanSharePage](modules/PlanSharePage.md)
1065. [PlanSharePage.test](modules/PlanSharePage.test.md)
1066. [scopedPageRender.test](modules/scopedPageRender.test.md)
1067. [graphLimitError](modules/graphLimitError.md)
1068. [modelRouting](modules/modelRouting.md)
1069. [RoutingCandidateComparison](modules/RoutingCandidateComparison.md)
1070. [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md)
1071. [ConnectAgentSteps](modules/ConnectAgentSteps.md)
1072. [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md)
1073. [modelRouting.test](modules/modelRouting.test.md)
1074. [protectedQueries](modules/protectedQueries.md)
1075. [AssignedAgentsSummary](modules/AssignedAgentsSummary.md)
1076. [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md)
1077. [TaskRoutingPanel](modules/TaskRoutingPanel.md)
1078. [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md)
1079. [AgentAccessPanel](modules/AgentAccessPanel.md)
1080. [AgentAccessPanel.test](modules/AgentAccessPanel.test.md)
1081. [EmailSettingsPanel](modules/EmailSettingsPanel.md)
1082. [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md)
1083. [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md)
1084. [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md)
1085. [QualificationKeysPanel](modules/QualificationKeysPanel.md)
1086. [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md)
1087. [RuntimeConfigSettings](modules/RuntimeConfigSettings.md)
1088. [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md)
1089. [SchedulingRulesSettings](modules/SchedulingRulesSettings.md)
1090. [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md)
1091. [PipelineTaskEvidence](modules/PipelineTaskEvidence.md)
1092. [usePipeline](modules/usePipeline.md)
1093. [AgentModelAdministration](modules/AgentModelAdministration.md)
1094. [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md)
1095. [TeamPage](modules/TeamPage.md)
1096. [AgentModelAdministration.test](modules/AgentModelAdministration.test.md)
1097. [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md)
1098. [TeamPage.test](modules/TeamPage.test.md)
1099. [TeamPage.transport.test](modules/TeamPage.transport.test.md)
1100. [routingCheck](modules/routingCheck.md)
1101. [RoutingCheckNotice](modules/RoutingCheckNotice.md)
1102. [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md)
1103. [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md)
1104. [TaskBulkReassign.test](modules/TaskBulkReassign.test.md)
1105. [TaskReassign](modules/TaskReassign.md)
1106. [TaskRoutingSummary](modules/TaskRoutingSummary.md)
1107. [TaskSelectionBar](modules/TaskSelectionBar.md)
1108. [safeUrl](modules/safeUrl.md)
1109. [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md)
1110. [ProjectRequestsTab](modules/ProjectRequestsTab.md)
1111. [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md)
1112. [TaskEvidenceHistory](modules/TaskEvidenceHistory.md)
1113. [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md)
1114. [TaskTimelinePanel](modules/TaskTimelinePanel.md)
1115. [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md)
1116. [TriageDetailPanel](modules/TriageDetailPanel.md)
1117. [TriageConvertSource](modules/TriageConvertSource.md)
1118. [ConvertTriageDrawer](modules/ConvertTriageDrawer.md)
1119. [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md)
1120. [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md)
1121. [ContextHelp](modules/ContextHelp.md)
1122. [AppTopNav](modules/AppTopNav.md)
1123. [AppTopNav.test](modules/AppTopNav.test.md)
1124. [ContextHelp.test](modules/ContextHelp.test.md)
1125. [shellViewport.test](modules/shellViewport.test.md)
1126. [AccountMenu.test](modules/AccountMenu.test.md)
1127. [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md)
1128. [SettingsPage](modules/SettingsPage.md)
1129. [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md)
1130. [SettingsPage.labels.test](modules/SettingsPage.labels.test.md)
1131. [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md)
1132. [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md)
1133. [taskFilterDefaults](modules/taskFilterDefaults.md)
1134. [TaskFiltersBar](modules/TaskFiltersBar.md)
1135. [TaskFiltersBar.test](modules/TaskFiltersBar.test.md)
1136. [taskViewParams](modules/taskViewParams.md)
1137. [taskViewParams.test](modules/taskViewParams.test.md)
1138. [taskViewState](modules/taskViewState.md)
1139. [savedViewState](modules/savedViewState.md)
1140. [useSavedViewManager](modules/useSavedViewManager.md)
1141. [savedViewState.test](modules/savedViewState.test.md)
1142. [taskFilters](modules/taskFilters.md)
1143. [taskFilters.test](modules/taskFilters.test.md)
1144. [taskState](modules/taskState.md)
1145. [ReleaseForm](modules/ReleaseForm.md)
1146. [KanbanStoppedLane](modules/KanbanStoppedLane.md)
1147. [PagedTaskBrowser](modules/PagedTaskBrowser.md)
1148. [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md)
1149. [StatusChangeControl](modules/StatusChangeControl.md)
1150. [TaskSupersedeForm](modules/TaskSupersedeForm.md)
1151. [TaskWorkPanel](modules/TaskWorkPanel.md)
1152. [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md)
1153. [TaskPostponement.test](modules/TaskPostponement.test.md)
1154. [TaskReadView](modules/TaskReadView.md)
1155. [TaskReadView.brief.test](modules/TaskReadView.brief.test.md)
1156. [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md)
1157. [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md)
1158. [TaskReadView.operatorKey.test](modules/TaskReadView.operatorKey.test.md)
1159. [TaskReadView.test](modules/TaskReadView.test.md)
1160. [TaskReassign.test](modules/TaskReassign.test.md)
1161. [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md)
1162. [TaskWorkPanel.test](modules/TaskWorkPanel.test.md)
1163. [taskSearchResults](modules/taskSearchResults.md)
1164. [CommandMenu](modules/CommandMenu.md)
1165. [AppShell](modules/AppShell.md)
1166. [App](modules/App.md)
1167. [App.legacyRoutes.test](modules/App.legacyRoutes.test.md)
1168. [AppShell.test](modules/AppShell.test.md)
1169. [CommandMenu.test](modules/CommandMenu.test.md)
1170. [taskStateChip](modules/taskStateChip.md)
1171. [PlanAgentDefinitionSection](modules/PlanAgentDefinitionSection.md)
1172. [DefinitionReasonsChip](modules/DefinitionReasonsChip.md)
1173. [taskRowParts](modules/taskRowParts.md)
1174. [DefinitionReasonsChip.test](modules/DefinitionReasonsChip.test.md)
1175. [KanbanCard](modules/KanbanCard.md)
1176. [KanbanColumn](modules/KanbanColumn.md)
1177. [KanbanColumn.test](modules/KanbanColumn.test.md)
1178. [TaskRow](modules/TaskRow.md)
1179. [StoppedWork.test](modules/StoppedWork.test.md)
1180. [TaskRow.test](modules/TaskRow.test.md)
1181. [src_main](modules/src_main.md)
1182. [SettingsPage.test](modules/SettingsPage.test.md)
1183. [accessibilityInvariants.test](modules/accessibilityInvariants.test.md)
1184. [teamMemberLabels](modules/teamMemberLabels.md)
1185. [InitiativeForm](modules/InitiativeForm.md)
1186. [InitiativeGroupHeader](modules/InitiativeGroupHeader.md)
1187. [RoadmapView](modules/RoadmapView.md)
1188. [RoadmapView.test](modules/RoadmapView.test.md)
1189. [sampleProject.test](modules/sampleProject.test.md)
1190. [templateDefaults](modules/templateDefaults.md)
1191. [ProjectForm](modules/ProjectForm.md)
1192. [ProjectForm.test](modules/ProjectForm.test.md)
1193. [TaskForm](modules/TaskForm.md)
1194. [AssigneePicker.test](modules/AssigneePicker.test.md)
1195. [GuardedTaskDrawer](modules/GuardedTaskDrawer.md)
1196. [BacklogPanel](modules/BacklogPanel.md)
1197. [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md)
1198. [TaskEditorDrawer](modules/TaskEditorDrawer.md)
1199. [TaskEditDrawer](modules/TaskEditDrawer.md)
1200. [GanttChart](modules/GanttChart.md)
1201. [GanttChart.test](modules/GanttChart.test.md)
1202. [TaskEditDrawer.test](modules/TaskEditDrawer.test.md)
1203. [ProjectTaskTree](modules/ProjectTaskTree.md)
1204. [ProjectTasksTab](modules/ProjectTasksTab.md)
1205. [ProjectTaskTree.test](modules/ProjectTaskTree.test.md)
1206. [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md)
1207. [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md)
1208. [TaskForm.focusField.test](modules/TaskForm.focusField.test.md)
1209. [TaskForm.test](modules/TaskForm.test.md)
1210. [TaskFormSections.test](modules/TaskFormSections.test.md)
1211. [CreateTriageDrawer](modules/CreateTriageDrawer.md)
1212. [GanttPage](modules/GanttPage.md)
1213. [GanttPage.test](modules/GanttPage.test.md)
1214. [MyWorkPage](modules/MyWorkPage.md)
1215. [MyWorkPage.test](modules/MyWorkPage.test.md)
1216. [TriagePage](modules/TriagePage.md)
1217. [TriagePage.test](modules/TriagePage.test.md)
1218. [ganttChrome.test](modules/ganttChrome.test.md)
1219. [visibleWork](modules/visibleWork.md)
1220. [KanbanBoard](modules/KanbanBoard.md)
1221. [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md)
1222. [KanbanBoard.test](modules/KanbanBoard.test.md)
1223. [TaskList](modules/TaskList.md)
1224. [TaskList.test](modules/TaskList.test.md)
1225. [overviewSignals](modules/overviewSignals.md)
1226. [PipelineView](modules/PipelineView.md)
1227. [assigneeDisplay.test](modules/assigneeDisplay.test.md)
1228. [overviewSignals.test](modules/overviewSignals.test.md)
1229. [TasksPage](modules/TasksPage.md)
1230. [backlogScope.test](modules/backlogScope.test.md)
1231. [TasksPage.board.test](modules/TasksPage.board.test.md)
1232. [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md)
1233. [TasksPage.test](modules/TasksPage.test.md)
1234. [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md)
1235. [visibleWork.test](modules/visibleWork.test.md)
1236. [workNumbers](modules/workNumbers.md)
1237. [OnTrackSummary](modules/OnTrackSummary.md)
1238. [StatusDistribution](modules/StatusDistribution.md)
1239. [IterationOutlook.test](modules/IterationOutlook.test.md)
1240. [CapacityTable](modules/CapacityTable.md)
1241. [TeamList](modules/TeamList.md)
1242. [CapacitySection](modules/CapacitySection.md)
1243. [CapacitySection.test](modules/CapacitySection.test.md)
1244. [IterationCapacityLine](modules/IterationCapacityLine.md)
1245. [TeamList.test](modules/TeamList.test.md)
1246. [IterationList](modules/IterationList.md)
1247. [AllIterationsDrawer](modules/AllIterationsDrawer.md)
1248. [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md)
1249. [PlanBlockersSection](modules/PlanBlockersSection.md)
1250. [PlanIterationDrawers](modules/PlanIterationDrawers.md)
1251. [PlanScheduleSection](modules/PlanScheduleSection.md)
1252. [PlanWorkSection](modules/PlanWorkSection.md)
1253. [projectDetailShared](modules/projectDetailShared.md)
1254. [MilestoneFormDrawer](modules/MilestoneFormDrawer.md)
1255. [MilestonesSection](modules/MilestonesSection.md)
1256. [PostUpdateDrawer](modules/PostUpdateDrawer.md)
1257. [ProjectHeaderFields](modules/ProjectHeaderFields.md)
1258. [ProjectReleasesTab](modules/ProjectReleasesTab.md)
1259. [ProjectReleasesTab.test](modules/ProjectReleasesTab.test.md)
1260. [ProjectSummaryTab](modules/ProjectSummaryTab.md)
1261. [ProjectUpdatesTab](modules/ProjectUpdatesTab.md)
1262. [WorkMetricsLine](modules/WorkMetricsLine.md)
1263. [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md)
1264. [MetricCount.test](modules/MetricCount.test.md)
1265. [planningLinks.test](modules/planningLinks.test.md)
1266. [AnalyticsPage](modules/AnalyticsPage.md)
1267. [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md)
1268. [scopedPages.test](modules/scopedPages.test.md)
1269. [AnalyticsPage.test](modules/AnalyticsPage.test.md)
1270. [OverviewPage](modules/OverviewPage.md)
1271. [GetStartedPanel.test](modules/GetStartedPanel.test.md)
1272. [OverviewPage.test](modules/OverviewPage.test.md)
1273. [PlanPage](modules/PlanPage.md)
1274. [planProgressPlacement.test](modules/planProgressPlacement.test.md)
1275. [GetStartedFlow.test](modules/GetStartedFlow.test.md)
1276. [PlanIterations.test](modules/PlanIterations.test.md)
1277. [PlanPage.test](modules/PlanPage.test.md)
1278. [ProjectDetailPage](modules/ProjectDetailPage.md)
1279. [ProjectDetailPage.test](modules/ProjectDetailPage.test.md)
1280. [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md)
1281. [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md)
1282. [ProjectsPage](modules/ProjectsPage.md)
1283. [ProjectsPage.test](modules/ProjectsPage.test.md)
1284. [destinationEmptyStates.test](modules/destinationEmptyStates.test.md)
1285. [vite.config](modules/vite.config.md)
1286. [vitest.config](modules/vitest.config.md)
1287. [create_agent_actor](modules/create_agent_actor.md)
1288. [generate_workchord_keys](modules/generate_workchord_keys.md)
1289. [setup_agent_team](modules/setup_agent_team.md)
1290. [build_agent_skills](modules/build_agent_skills.md)
1291. [build_frontend_image_identity](modules/build_frontend_image_identity.md)
1292. [android_qualification](modules/android_qualification.md)
1293. [android_web_peer](modules/android_web_peer.md)
1294. [apt_runtime](modules/apt_runtime.md)
1295. [browser_performance](modules/browser_performance.md)
1296. [browser_planning_inputs](modules/browser_planning_inputs.md)
1297. [browser_worker](modules/browser_worker.md)
1298. [browser_managed_work](modules/browser_managed_work.md)
1299. [browser_write_readback](modules/browser_write_readback.md)
1300. [check_markdown_links](modules/check_markdown_links.md)
1301. [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md)
1302. [check_postgresql_documentation](modules/check_postgresql_documentation.md)
1303. [ci_runtime](modules/ci_runtime.md)
1304. [classify_change_scope](modules/classify_change_scope.md)
1305. [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md)
1306. [postgres_runtime](modules/postgres_runtime.md)
1307. [qualify_iteration_job](modules/qualify_iteration_job.md)
1308. [run_android_checks](modules/run_android_checks.md)
1309. [run_disposable_checks](modules/run_disposable_checks.md)
1310. [select_backend_tests](modules/select_backend_tests.md)
1311. [serve_disposable_api](modules/serve_disposable_api.md)
1312. [serve_disposable_oidc](modules/serve_disposable_oidc.md)
1313. [test_apt_runtime](modules/test_apt_runtime.md)
1314. [test_check_markdown_links](modules/test_check_markdown_links.md)
1315. [test_ci_runtime](modules/test_ci_runtime.md)
1316. [test_classify_change_scope](modules/test_classify_change_scope.md)
1317. [test_database_shards](modules/test_database_shards.md)
1318. [test_native_runtimes](modules/test_native_runtimes.md)
1319. [test_select_backend_tests](modules/test_select_backend_tests.md)
1320. [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md)
1321. [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md)
1322. [generate_agent_team_contract](modules/generate_agent_team_contract.md)
1323. [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md)
1324. [generate_client_contract](modules/generate_client_contract.md)
1325. [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md)
1326. [load_common](modules/load_common.md)
1327. [collect](modules/collect.md)
1328. [result](modules/result.md)
1329. [compare](modules/compare.md)
1330. [finalize](modules/finalize.md)
1331. [qualify](modules/qualify.md)
1332. [resilience](modules/resilience.md)
1333. [run](modules/run.md)
1334. [seal](modules/seal.md)
1335. [seed](modules/seed.md)
1336. [source_binding](modules/source_binding.md)
1337. [local_baseline](modules/local_baseline.md)
1338. [service_worksets](modules/service_worksets.md)
1339. [export_acceptance_artifacts](modules/export_acceptance_artifacts.md)
1340. [isolated_rehearsal](modules/isolated_rehearsal.md)
1341. [record_release_deployment](modules/record_release_deployment.md)
1342. [seed_adoption_env](modules/seed_adoption_env.md)
1343. [write_deployment_record](modules/write_deployment_record.md)

## Module-level side effects

| Module | Import-time calls |
|--------|-------------------|
| [acceptance_artifacts](modules/acceptance_artifacts.md) | `RECEIPT_NAME = re.compile`, `PUBLIC_PIN_NAME = re.compile` |
| [build_identity](modules/build_identity.md) | `BUILD_IDENTITY_PATH = Path` |
| [iteration_release](modules/iteration_release.md) | `SHA = re.compile`, `ENVIRONMENT_NAME = re.compile`, `DEPLOYMENT_ENVIRONMENT = re.compile`, `REMOTE_NAME = re.compile` |
| [iteration_review](modules/iteration_review.md) | `SERVER_APPROVAL_FEATURES = frozenset` |
| [app_database](modules/app_database.md) | `settings = get_settings`, `database_configuration = parse_database_configuration`, `engine = create_async_engine`, `install_database_instrumentation`, `async_session_maker = async_sessionmaker` |
| [database_config](modules/database_config.md) | `_POSTGRESQL_CONNECTION_QUERY_KEYS = frozenset`, `_APPLICATION_NAME_PATTERN = re.compile`, `_POSTGRESQL_ROLE_PATTERN = re.compile` |
| [catalog](modules/catalog.md) | `TARGET_OWNED_TABLES = frozenset`, `TEXT_JSON_COLUMNS = frozenset` |
| [database_migration_closeout](modules/database_migration_closeout.md) | `POSTGRESQL_VERSION_PATTERN = re.compile`, `SAFE_IDENTIFIER_PATTERN = re.compile`, `APPLICATION_VERSION_PATTERN = re.compile`, `RELEASE_GATE_IDS = tuple`, `NON_WAIVABLE_TASKS = frozenset`, `NON_WAIVABLE_GATES = frozenset` |
| [database_migration_cutover](modules/database_migration_cutover.md) | `SHA256_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `IMAGE_PATTERN = re.compile`, `GATE_IDS = tuple`, `OPERATOR_ROLES = frozenset`, `DOCUMENTATION_CHECKS = frozenset`, `QUALIFICATION_GATES = frozenset` |
| [source](modules/source.md) | `DRAIN_EVIDENCE_MAX_AGE = timedelta` |
| [transfer](modules/transfer.md) | `MIGRATION_LOADER_LOCK_NAMESPACE = int.from_bytes`, `REPAIR_OWNED_TABLES = frozenset` |
| [database_runtime](modules/database_runtime.md) | `logger = logging.getLogger`, `T = TypeVar`, `RETRYABLE_TRANSACTION_SQLSTATES = frozenset`, `RETRYABLE_CONNECTION_SQLSTATES = frozenset` |
| [app_main](modules/app_main.md) | `settings = get_settings`, `app = FastAPI`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.add_middleware`, `app.add_middleware`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `mount_mcp_http` |
| [app_maintenance](modules/app_maintenance.md) | `SAFE_HTTP_METHODS = frozenset`, `_CORRELATION_ID_PATTERN = re.compile` |
| [mcp_agent_tools](modules/mcp_agent_tools.md) | `_AGENT_ASSIGNMENT_CREATE_ADAPTER = TypeAdapter`, `_AGENT_ASSIGNMENT_UPDATE_ADAPTER = TypeAdapter`, `_AGENT_WORK_BEGIN_ADAPTER = TypeAdapter` |
| [mcp_server](modules/mcp_server.md) | `_http_agent_key = ContextVar`, `READ_ONLY_TOOL = ToolAnnotations`, `WRITE_TOOL = ToolAnnotations`, `REMOVAL_TOOL = ToolAnnotations`, `mcp = create_mcp_server` |
| [migrations_env](modules/migrations_env.md) | `settings = get_settings`, `database_configuration = parse_database_configuration`, `config.set_main_option`, `fileConfig`, `run_migrations_offline`, `run_migrations_online` |
| [models_agent](modules/models_agent.md) | `TeamMemberProfile.agent_connected = column_property` |
| [models_calendar](modules/models_calendar.md) | `iteration_annual_calendars = Table`, `profile_annual_calendars = Table` |
| [delivery_observation](modules/delivery_observation.md) | `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen` |
| [models_execution_usage](modules/models_execution_usage.md) | `event.listen`, `event.listen` |
| [recovery](modules/recovery.md) | `event.listen` |
| [models_release](modules/models_release.md) | `release_tasks = Table` |
| [models_runtime_observation](modules/models_runtime_observation.md) | `event.listen` |
| [models_task_replacement](modules/models_task_replacement.md) | `Task.successor_task_id = column_property`, `Task.successor_kind = column_property` |
| [team_member](modules/team_member.md) | `TeamMember.assignee_kind = column_property` |
| [observability](modules/observability.md) | `logger = logging.getLogger` |
| [refusal_next_steps](modules/refusal_next_steps.md) | `_RECORD_PROVENANCE = _step`, `_ASSIGN_INDEPENDENT_VERIFIER = _step`, `_READY_TEAM_ACTOR = _step`, `NOT_REFUSAL_CODES = frozenset` |
| [routers_agent](modules/routers_agent.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [agent_catalog](modules/agent_catalog.md) | `router = APIRouter` |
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
| [routers_identity](modules/routers_identity.md) | `router = APIRouter` |
| [routers_intake](modules/routers_intake.md) | `router = APIRouter` |
| [iterations](modules/iterations.md) | `router = APIRouter` |
| [labels](modules/labels.md) | `router = APIRouter` |
| [routers_llm](modules/routers_llm.md) | `router = APIRouter` |
| [maintenance_windows](modules/maintenance_windows.md) | `router = APIRouter` |
| [outbound_webhooks](modules/outbound_webhooks.md) | `router = APIRouter` |
| [plan_shares](modules/plan_shares.md) | `router = APIRouter` |
| [projects](modules/projects.md) | `router = APIRouter` |
| [request_sources](modules/request_sources.md) | `router = APIRouter` |
| [saved_views](modules/saved_views.md) | `router = APIRouter` |
| [routers_scheduling_rules](modules/routers_scheduling_rules.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [routers_session](modules/routers_session.md) | `router = APIRouter` |
| [snapshots](modules/snapshots.md) | `router = APIRouter` |
| [routers_system_settings](modules/routers_system_settings.md) | `router = APIRouter` |
| [routers_task_domain](modules/routers_task_domain.md) | `router = APIRouter` |
| [tasks](modules/tasks.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [routers_team](modules/routers_team.md) | `router = APIRouter` |
| [templates](modules/templates.md) | `router = APIRouter` |
| [time_entries](modules/time_entries.md) | `router = APIRouter` |
| [routers_triage](modules/routers_triage.md) | `router = APIRouter` |
| [runtime_telemetry](modules/runtime_telemetry.md) | `metrics = MetricRegistry`, `activity = RuntimeActivity`, `correlation_id_context = ContextVar` |
| [schemas_agent](modules/schemas_agent.md) | `SUPPORTED_AGENT_SCOPES = frozenset`, `HARNESS_KIND_PATTERN = re.compile` |
| [agent_routing](modules/agent_routing.md) | `MAX_REASON_CODES = len` |
| [agent_team_setup](modules/agent_team_setup.md) | `_BINDING_KEY_RE = re.compile`, `AGENT_TEAM_ROLE_RULE_FIELDS = frozenset`, `SECRET_QUERY_KEYS = frozenset` |
| [schemas_gantt](modules/schemas_gantt.md) | `GanttTask.model_rebuild` |
| [schemas_release](modules/schemas_release.md) | `DEPLOYMENT_CLOCK_SKEW = timedelta` |
| [schemas_task](modules/schemas_task.md) | `TaskResponse.model_rebuild` |
| [agent_readiness](modules/agent_readiness.md) | `DEFAULT_AGENT_CAPABILITY_SLUGS = frozenset`, `DEFINITION_CRITERION_KEYS = frozenset`, `DESCRIPTION_SIGNAL_PATTERN = re.compile`, `BULLET_PATTERN = re.compile` |
| [agent_routing_observability](modules/agent_routing_observability.md) | `MAX_ROUTING_OPERATIONAL_EXCLUSIONS = min`, `_COMMON_FIELDS = frozenset`, `_INTEGER_FIELDS = frozenset`, `_BOOLEAN_FIELDS = frozenset`, `_DIGEST_FIELDS = frozenset`, `_CODE_LIST_FIELDS = frozenset`, `_EXCLUSION_FIELDS = frozenset` |
| [agent_routing_policy](modules/agent_routing_policy.md) | `MODEL_FAILURE_CATEGORIES = frozenset`, `SERVER_OWNED_ROUTING_SNAPSHOT_SCHEMAS = frozenset`, `CONTEXT_TIER_ORDER = MappingProxyType`, `EFFORT_ORDER = MappingProxyType`, `COST_TIER_ORDER = MappingProxyType`, `LATENCY_TIER_ORDER = MappingProxyType`, `DIFFICULTY_BAND_ORDER = MappingProxyType`, `REVIEW_MODE_ORDER = MappingProxyType`, `ROUTING_SKILL_KEYS = frozenset`, `CAPABILITY_LABEL_SKILL_KEYS = MappingProxyType`, `REASON_CODE_RULES = MappingProxyType`, `ASSESSMENT_REASON_CODES = frozenset`, `VALID_ASSIGNMENT_INTENTS = MappingProxyType` |
| [agent_routing_rollout](modules/agent_routing_rollout.md) | `_BLOCKER_CODE_PATTERN = re.compile`, `_TOPOLOGY_ID_PATTERN = re.compile`, `_topology_readiness_context = ContextVar` |
| [agent_service](modules/agent_service.md) | `ALL_AGENT_SCOPES = sorted` |
| [agent_skill_bundle_service](modules/agent_skill_bundle_service.md) | `logger = logging.getLogger` |
| [agent_team_setup_service](modules/agent_team_setup_service.md) | `CALLER_PRESENCE_BLOCKERS = frozenset` |
| [agent_work_service](modules/agent_work_service.md) | `logger = logging.getLogger` |
| [assignee_recommendation_service](modules/assignee_recommendation_service.md) | `TOKEN_PATTERN = re.compile` |
| [email_settings_service](modules/email_settings_service.md) | `logger = logging.getLogger` |
| [execution_planning_window](modules/execution_planning_window.md) | `PLANNING_ONLY_FIELDS = frozenset` |
| [github_status_service](modules/github_status_service.md) | `logger = logging.getLogger` |
| [import_review_service](modules/import_review_service.md) | `_DIGEST_PATTERN = re.compile` |
| [language_service](modules/language_service.md) | `_CYRILLIC_RE = re.compile`, `_LATIN_RE = re.compile`, `logger = logging.getLogger` |
| [llm_service](modules/llm_service.md) | `logger = logging.getLogger` |
| [maintenance_window_service](modules/maintenance_window_service.md) | `MAX_WINDOW = timedelta` |
| [notification_service](modules/notification_service.md) | `logger = logging.getLogger` |
| [outbound_webhook_service](modules/outbound_webhook_service.md) | `logger = logging.getLogger` |
| [planning_window_reconciliation](modules/planning_window_reconciliation.md) | `_EVIDENCE_DIGEST = re.compile`, `_SNAPSHOT_CACHE = OrderedDict`, `_CACHE_LOCK = Lock` |
| [project_github_repository_service](modules/project_github_repository_service.md) | `_REPOSITORY = re.compile` |
| [routing_calibration_contract_service](modules/routing_calibration_contract_service.md) | `_REVIEW_CLOCK_SKEW = timedelta` |
| [scheduler_service](modules/scheduler_service.md) | `logger = logging.getLogger` |
| [scheduling_rules_service](modules/scheduling_rules_service.md) | `logger = logging.getLogger`, `CONDITION_PATTERN = re.compile` |
| [session_service](modules/session_service.md) | `_SESSION_TOKEN_PATTERN = re.compile` |
| [snapshot_service](modules/snapshot_service.md) | `SNAPSHOTS_DIR = Path`, `SNAPSHOT_REASON_PATTERN = re.compile`, `SNAPSHOT_FILENAME_PATTERN = re.compile` |
| [system_settings_service](modules/system_settings_service.md) | `logger = logging.getLogger`, `LEGACY_EMAIL_SETTINGS_FILE = Path` |
| [task_display_state](modules/task_display_state.md) | `STORED_STATES = tuple` |
| [task_reactivation_service](modules/task_reactivation_service.md) | `logger = logging.getLogger` |
| [task_replacement_service](modules/task_replacement_service.md) | `logger = logging.getLogger` |
| [task_routing_service](modules/task_routing_service.md) | `_TEXT_ROUTING = re.compile`, `_FIRST_SENTENCE = re.compile`, `_INLINE = re.compile`, `_MOVES = re.compile`, `_REVIEWER = re.compile`, `_INDEPENDENT = re.compile` |
| [web_intake_service](modules/web_intake_service.md) | `default_web_intake_rate_limiter = WebIntakeRateLimiter` |
| [settings_read](modules/settings_read.md) | `READABLE_SETTINGS_PATHS = frozenset` |
| [github_links](modules/github_links.md) | `_FULL_COMMIT_SHA = re.compile` |
| [text_similarity](modules/text_similarity.md) | `TOKEN_PATTERN = re.compile` |
| [test_autonomy_foundation](modules/test_autonomy_foundation.md) | `NOW = datetime` |
| [test_server_acceptance](modules/test_server_acceptance.md) | `NOW = datetime.now(UTC).replace`, `PRIVATE_KEY = Ed25519PrivateKey.from_private_bytes`, `PUBLIC_KEY_BYTES = PRIVATE_KEY.public_key().public_bytes`, `PUBLIC_KEY_BASE64 = base64.b64encode(PUBLIC_KEY_BYTES).decode` |
| [test_work_package_service](modules/test_work_package_service.md) | `DIGESTS = tuple` |
| [conftest](modules/conftest.md) | `os.environ.setdefault` |
| [postgresql_migrations_env](modules/postgresql_migrations_env.md) | `run_migrations_offline`, `run_migrations_online` |
| [test_catalog_effort_migration](modules/test_catalog_effort_migration.md) | `_CATALOG_ROW = text` |
| [test_populated_history_migration](modules/test_populated_history_migration.md) | `PROJECTS_CREATED = datetime` |
| [test_project_github_repositories_migration](modules/test_project_github_repositories_migration.md) | `MIGRATION = importlib.import_module` |
| [test_release_move_archive_migration](modules/test_release_move_archive_migration.md) | `MIGRATION = importlib.import_module` |
| [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md) | `_CONTRACT_ROW = text` |
| [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md) | `_CATALOG_ROW = text`, `_KEY_ROW = text` |
| [test_run_harness_session_migration](modules/test_run_harness_session_migration.md) | `MIGRATION = importlib.import_module` |
| [test_task_postponement_migration](modules/test_task_postponement_migration.md) | `AT = datetime` |
| [test_task_supersession_migration](modules/test_task_supersession_migration.md) | `MIGRATION = importlib.import_module` |
| [test_android_cleanup](modules/test_android_cleanup.md) | `sys.path.insert` |
| [test_load_seed_postgresql](modules/test_load_seed_postgresql.md) | `sys.path.insert` |
| [test_load_tooling](modules/test_load_tooling.md) | `sys.path.insert` |
| [test_routing_evidence](modules/test_routing_evidence.md) | `sys.path.insert` |
| [support_database](modules/support_database.md) | `TEST_DATABASE_PATTERN = re.compile`, `TEST_RUNTIME_ROLE_PATTERN = re.compile`, `DEFAULT_POSTGRES_HOSTS = frozenset`, `ADMIN_DATABASES = frozenset` |
| [legacy_iteration](modules/legacy_iteration.md) | `legacy_iterations = Table` |
| [test_agent_discovery_report](modules/test_agent_discovery_report.md) | `NOW = datetime.fromisoformat` |
| [test_agent_key_delivery](modules/test_agent_key_delivery.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module`, `posix_only = pytest.mark.skipif` |
| [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module` |
| [test_agent_routing_service](modules/test_agent_routing_service.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md) | `pytestmark = pytest.mark.usefixtures`, `_FIXED_NOW = datetime` |
| [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md) | `ROLE_GUIDES = sorted` |
| [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_team_setup](modules/test_agent_team_setup.md) | `pytestmark = pytest.mark.usefixtures`, `both_databases = pytest.mark.parametrize` |
| [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md) | `SPEC = importlib.util.spec_from_file_location`, `setup_agent_team = importlib.util.module_from_spec`, `SPEC.loader.exec_module` |
| [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md) | `FIXED_NOW = datetime` |
| [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md) | `FIXTURE = json.loads` |
| [test_dependency_date_cascade](modules/test_dependency_date_cascade.md) | `PLANNED_START = date`, `LATER_START = date` |
| [test_execution_reconciliation](modules/test_execution_reconciliation.md) | `database_engines = pytest.mark.parametrize` |
| [test_github_release_publication](modules/test_github_release_publication.md) | `PUBLISHED_AT = datetime` |
| [test_iteration_hooks](modules/test_iteration_hooks.md) | `CLI = Path(sys.executable).with_name` |
| [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md) | `needs_docker = pytest.mark.skipif` |
| [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md) | `READ_NAME = re.compile` |
| [test_native_connections](modules/test_native_connections.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode` |
| [test_observer_sessions](modules/test_observer_sessions.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode`, `OBSERVER_CAP = timedelta`, `PERSON_CAP = timedelta` |
| [test_plan_checkpoints](modules/test_plan_checkpoints.md) | `READY = dict` |
| [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_refusal_next_steps](modules/test_refusal_next_steps.md) | `CODE_SHAPE = re.compile` |
| [test_release_disconnected_work](modules/test_release_disconnected_work.md) | `pytestmark = pytest.mark.usefixtures`, `STALE = timedelta` |
| [test_review_provenance](modules/test_review_provenance.md) | `database_engines = pytest.mark.parametrize` |
| [test_review_provenance_transports](modules/test_review_provenance_transports.md) | `databases = pytest.mark.parametrize` |
| [test_runner_lifecycle](modules/test_runner_lifecycle.md) | `example = _load_example`, `SUPPORTED = list`, `OLDER = sorted` |
| [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md) | `TODAY = date`, `NOW = datetime.fromisoformat` |
| [test_team_pm_recovery](modules/test_team_pm_recovery.md) | `DATABASES = pytest.mark.parametrize` |
| [test_team_topology_read](modules/test_team_topology_read.md) | `pytestmark = pytest.mark.usefixtures` |
| [single-page-toolbar](modules/single-page-toolbar.md) | `CALL = Symbol`, `DYNAMIC = Symbol`, `ALL = Symbol`, `WRAPPERS = Set`, `ELEMENT_FACTORIES = Set`, `MUTATING_METHODS = Set`, `PER_ITEM_METHODS = Set`, `exportCache = Map` |
| [check-bundle-budget](modules/check-bundle-budget.md) | `BUDGETS = freeze` |
| [check-query-feedback](modules/check-query-feedback.md) | `HOOK_KINDS = Map` |
| [check-tailwind-classes](modules/check-tailwind-classes.md) | `semanticRoots = Set`, `colorUtilityPrefixes = sort`, `colorUtilitySource = join`, `semanticRootSource = join`, `semanticClassPattern = RegExp`, `legacyClassPattern = RegExp`, `rawPaletteClassPattern = RegExp`, `darkVariantClassPattern = RegExp`, `arbitraryColorClassPattern = RegExp`, `translucentSemanticTextPattern = RegExp`, `globalsCss = readFileSync`, `semanticColorNames = Set` |
| [check-task-selection-layout](modules/check-task-selection-layout.md) | `appUrl = arg`, `pagePath = arg`, `devtoolsUrl = arg`, `shotsDir = arg`, `maxFirstRow = Number`, `log` |
| [find-unread-i18n-keys](modules/find-unread-i18n-keys.md) | `srcRoot = resolve`, `resourceFiles = Set`, `sourceFiles = filesUnder`, `parsed = Map`, `importMaps = Map`, `english = get`, `englishObject = resolveObject`, `translationProperty = find`, `fullKeys = Set`, `keyLocations = Map`, `subtreeKeys = Map`, `flattenResolved`, `usedLiterals = Set`, `dynamicPrefixes = Set`, `dynamicLookups = Map`, `usedSubtrees = Set`, `relevantDynamicPrefixes = sort`, `unmatched = filter`, `sort`, `retiredUnread = filter`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log` |
| [find-unused-exports](modules/find-unused-exports.md) | `srcRoot = resolve`, `scopes = flatMap`, `sourceFiles = filesUnder`, `parsed = Map`, `exports = Map`, `imported = Map`, `selected = sort`, `log`, `log`, `log` |
| [App.legacyRoutes.test](modules/App.legacyRoutes.test.md) | `mock`, `mock`, `describe` |
| [App](modules/App.md) | `OverviewPage = lazy`, `LandingPage = lazy`, `PlanPage = lazy`, `PlanSharePage = lazy`, `TeamPage = lazy`, `TasksPage = lazy`, `MyWorkPage = lazy`, `NativeConnectionPage = lazy`, `TriagePage = lazy`, `ProjectsPage = lazy`, `ProjectDetailPage = lazy`, `ProjectReleaseDetailPage = lazy`, `GanttPage = lazy`, `AnalyticsPage = lazy`, `SettingsPage = lazy`, `NotFoundPage = lazy` |
| [UserSessionBadge.test](modules/UserSessionBadge.test.md) | `sessionServiceMock = hoisted`, `mock`, `describe` |
| [AdminLockedSurface.test](modules/AdminLockedSurface.test.md) | `adminAccess = hoisted`, `mock`, `mock`, `describe` |
| [AdminViewIndicator.test](modules/AdminViewIndicator.test.md) | `mock`, `describe` |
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
| [CapacitySection.test](modules/CapacitySection.test.md) | `mock`, `mock`, `mock`, `it`, `capacityApi = hoisted`, `mock`, `mock`, `mock`, `it`, `it`, `it` |
| [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md) | `team = hoisted`, `planning = hoisted`, `mock`, `mock`, `beforeEach`, `describe` |
| [TeamForm.test](modules/TeamForm.test.md) | `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |
| [TeamList.test](modules/TeamList.test.md) | `team = hoisted`, `mock`, `iterations = hoisted`, `mock`, `describe` |
| [Button.test](modules/Button.test.md) | `describe` |
| [Button](modules/Button.md) | `Button = forwardRef` |
| [ButtonLink.test](modules/ButtonLink.test.md) | `describe`, `describe` |
| [ButtonLink](modules/ButtonLink.md) | `ButtonLink = forwardRef` |
| [Checkbox](modules/Checkbox.md) | `Checkbox = forwardRef` |
| [Input.test](modules/Input.test.md) | `describe` |
| [Input](modules/Input.md) | `Input = forwardRef` |
| [Select.test](modules/Select.test.md) | `describe` |
| [Select](modules/Select.md) | `Select = forwardRef` |
| [Textarea](modules/Textarea.md) | `Textarea = forwardRef` |
| [dialogLayer](modules/dialogLayer.md) | `focusableSelector = join` |
| [formControlLabels.test](modules/formControlLabels.test.md) | `root = resolve`, `LABEL_WRAPPERS = Set`, `it` |
| [iconButtonTooltips.test](modules/iconButtonTooltips.test.md) | `root = resolve`, `it` |
| [ToastProvider.test](modules/ToastProvider.test.md) | `describe` |
| [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md) | `afterEach`, `it`, `it` |
| [toast](modules/toast.md) | `ToastContext = createContext` |
| [GanttChart.test](modules/GanttChart.test.md) | `ganttServiceMock = hoisted`, `mock`, `mock`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md) | `t = bind` |
| [TaskEditDrawer.test](modules/TaskEditDrawer.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `it`, `it` |
| [UnscheduledTasks.test](modules/UnscheduledTasks.test.md) | `it`, `it`, `it`, `it` |
| [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `planningMock = hoisted`, `exportMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [IterationForm.test](modules/IterationForm.test.md) | `planningMock = hoisted`, `mock`, `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `calendarServiceMock = hoisted`, `iterationStoreMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [AppShell.test](modules/AppShell.test.md) | `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md) | `services = hoisted`, `mock`, `mock`, `describe` |
| [AppSidebar.test](modules/AppSidebar.test.md) | `planningSummaryMock = hoisted`, `triageServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [AppTopNav.test](modules/AppTopNav.test.md) | `planningSummaryMock = hoisted`, `triageServiceMock = hoisted`, `scopeServiceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [BareLayout.test](modules/BareLayout.test.md) | `describe` |
| [CommandMenu.test](modules/CommandMenu.test.md) | `lookup = hoisted`, `mock`, `projects = hoisted`, `mock`, `savedViews = hoisted`, `mock`, `iterations = hoisted`, `mock`, `describe` |
| [ContextHelp.test](modules/ContextHelp.test.md) | `describe` |
| [ScopeBar.test](modules/ScopeBar.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [planProgressPlacement.test](modules/planProgressPlacement.test.md) | `mocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [shellViewport.test](modules/shellViewport.test.md) | `planningSummaryMock = hoisted`, `scopeServiceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe` |
| [CapacityIssueList.test](modules/CapacityIssueList.test.md) | `describe` |
| [PlanReturnBar.test](modules/PlanReturnBar.test.md) | `describe` |
| [PlanShareSection.test](modules/PlanShareSection.test.md) | `service = hoisted`, `mock`, `describe` |
| [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md) | `reader = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md) | `describe` |
| [ProjectForm.test](modules/ProjectForm.test.md) | `projects = hoisted`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `describe` |
| [ProjectForm](modules/ProjectForm.md) | `projectStatusValues = map`, `projectHealthValues = map` |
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
| [KanbanColumn.test](modules/KanbanColumn.test.md) | `mock`, `mock`, `describe`, `describe` |
| [MetricCount.test](modules/MetricCount.test.md) | `service = hoisted`, `mock`, `describe` |
| [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md) | `lookup = hoisted`, `mock`, `mock`, `beforeEach`, `it`, `it` |
| [PersonCapacity.test](modules/PersonCapacity.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it`, `it` |
| [PipelineTaskEvidence](modules/PipelineTaskEvidence.md) | `RUN_STATUSES = Set`, `MODEL_TRUST_STATES = Set` |
| [PipelineView](modules/PipelineView.md) | `HUMAN_GATED_STAGES = Set` |
| [QuickCapture.test](modules/QuickCapture.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `it`, `it`, `it`, `it` |
| [SavedViewsControl](modules/SavedViewsControl.md) | `t = bind` |
| [StoppedWork.test](modules/StoppedWork.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md) | `describe` |
| [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md) | `t = bind` |
| [TaskBriefEditor.test](modules/TaskBriefEditor.test.md) | `describe` |
| [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskBulkReassign.test](modules/TaskBulkReassign.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskDependencySelector](modules/TaskDependencySelector.md) | `t = bind` |
| [TaskDiscussion.test](modules/TaskDiscussion.test.md) | `service = hoisted`, `mock`, `describe` |
| [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `it`, `it.each(['labels', 'brief', 'effort'])`, `it` |
| [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md) | `history = hoisted`, `briefs = hoisted`, `reviews = hoisted`, `mock`, `describe`, `it`, `it` |
| [TaskFiltersBar.test](modules/TaskFiltersBar.test.md) | `mock`, `mock`, `mock`, `describe` |
| [TaskForm.focusField.test](modules/TaskForm.focusField.test.md) | `api = hoisted`, `mock`, `mock`, `describe` |
| [TaskForm.test](modules/TaskForm.test.md) | `api = hoisted`, `mock`, `describe`, `describe` |
| [TaskFormSections.test](modules/TaskFormSections.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskList.test](modules/TaskList.test.md) | `taskServiceMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `teamMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `describe`, `describe`, `describe` |
| [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md) | `service = hoisted`, `mock`, `mock`, `describe` |
| [TaskPostponement.test](modules/TaskPostponement.test.md) | `service = hoisted`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [TaskReadView.brief.test](modules/TaskReadView.brief.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `it.each(['en', 'ru'])` |
| [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `task = fixture`, `other = fixture`, `beforeEach`, `describe` |
| [TaskReadView.operatorKey.test](modules/TaskReadView.operatorKey.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskReadView.test](modules/TaskReadView.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [TaskReassign.test](modules/TaskReassign.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe` |
| [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md) | `service = hoisted`, `mock`, `mock`, `describe`, `describe` |
| [TaskReviewHistory.test](modules/TaskReviewHistory.test.md) | `mock`, `it` |
| [TaskRow.test](modules/TaskRow.test.md) | `describe` |
| [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md) | `service = hoisted`, `iterations = hoisted`, `mock`, `mock`, `describe` |
| [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md) | `taskServiceMock = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [TaskTimelinePanel](modules/TaskTimelinePanel.md) | `t = bind`, `LOOPBACK_HOSTS = Set` |
| [TaskWorkPanel.test](modules/TaskWorkPanel.test.md) | `service = hoisted`, `mock`, `mock`, `onNavigate = fn`, `describe`, `it`, `describe`, `describe`, `describe`, `it` |
| [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md) | `service = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it.each([true, false])`, `it` |
| [assigneeDisplay.test](modules/assigneeDisplay.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [taskDraftStorage.test](modules/taskDraftStorage.test.md) | `it` |
| [useDraftDismissal.test](modules/useDraftDismissal.test.md) | `it`, `describe`, `it` |
| [useSavedViewManager](modules/useSavedViewManager.md) | `t = bind` |
| [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md) | `agentServiceMock = hoisted`, `useAdminAccessMock = hoisted`, `mock`, `mock`, `describe`, `describe`, `describe` |
| [AgentModelAdministration.test](modules/AgentModelAdministration.test.md) | `agentAccessMock = hoisted`, `adminAccessMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md) | `mock`, `mock`, `mock`, `service = mocked`, `teams = mocked`, `beforeEach`, `afterEach`, `describe` |
| [ConnectionSteps.test](modules/ConnectionSteps.test.md) | `catalogMock = hoisted`, `mock`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [ImportTeamModal.test](modules/ImportTeamModal.test.md) | `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |
| [TeamProfileManager.test](modules/TeamProfileManager.test.md) | `teamServiceMock = hoisted`, `planningMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [directoryModel.test](modules/directoryModel.test.md) | `NOW = parse`, `describe`, `describe`, `describe` |
| [TriageList.test](modules/TriageList.test.md) | `describe` |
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
| [manifestLocations.test](modules/manifestLocations.test.md) | `describe`, `describe` |
| [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md) | `describe` |
| [agentTeamSetup_masters](modules/agentTeamSetup_masters.md) | `AGENT_TEAM_STEP_DEFINITIONS = map` |
| [runtimeOfMember.test](modules/runtimeOfMember.test.md) | `describe` |
| [statusScopes.test](modules/statusScopes.test.md) | `describe` |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | `server = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe` |
| [GetStartedPanel.test](modules/GetStartedPanel.test.md) | `server = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe` |
| [NextStepEmptyState.test](modules/NextStepEmptyState.test.md) | `progress = hoisted`, `mock`, `afterEach`, `describe` |
| [getStartedVisibility](modules/getStartedVisibility.md) | `useGetStartedVisibility = create` |
| [sampleProject.test](modules/sampleProject.test.md) | `mock`, `mock`, `queryClients = Set`, `beforeEach`, `afterEach`, `describe` |
| [sampleProjectStore](modules/sampleProjectStore.md) | `useSampleProject = create` |
| [setupReturn](modules/setupReturn.md) | `useSetupReturn = create` |
| [AccountMenu.test](modules/AccountMenu.test.md) | `service = hoisted`, `mock`, `team = hoisted`, `mock`, `topBarMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md) | `describe` |
| [IdentityProvider.test](modules/IdentityProvider.test.md) | `service = hoisted`, `mock`, `describe` |
| [accountMenuRow](modules/accountMenuRow.md) | `AccountMenuRowContext = createContext` |
| [identityContext](modules/identityContext.md) | `IdentityContext = createContext` |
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
| [planWork.test](modules/planWork.test.md) | `describe` |
| [russianNames.test](modules/russianNames.test.md) | `ALLOWED_STRINGS = Set`, `describe` |
| [seedDisplay.test](modules/seedDisplay.test.md) | `describe` |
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
| [GanttPage.test](modules/GanttPage.test.md) | `ganttServiceMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [LandingPage.test](modules/LandingPage.test.md) | `it`, `it` |
| [MyWorkPage.test](modules/MyWorkPage.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `it`, `it`, `it`, `it`, `it.each(['active', 'review', 'inbox'])`, `describe`, `describe`, `it.each(['active', 'queued', 'blocked', 'awaiting_review', 'review'])`, `it`, `it.each(['active', 'inbox'])`, `it`, `it`, `it` |
| [NativeConnectionPage.test](modules/NativeConnectionPage.test.md) | `service = hoisted`, `mock`, `request = repeat`, `describe` |
| [OverviewPage.test](modules/OverviewPage.test.md) | `api = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md) | `agentServiceMock = hoisted`, `useAdminAccessMock = hoisted`, `useAgentAccessMock = hoisted`, `mock`, `useKeylessReaderMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [PlanIterations.test](modules/PlanIterations.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [PlanPage.test](modules/PlanPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `scheduleReady = summary`, `describe`, `describe` |
| [PlanSharePage.test](modules/PlanSharePage.test.md) | `planShareServiceMock = hoisted`, `mock`, `describe` |
| [ProjectDetailPage.test](modules/ProjectDetailPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `it`, `it` |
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
])`, `it`, `it`, `it`, `it`, `it`, `it`, `it.each(['project', 'release'] as const)`, `it`, `it`, `it`, `it`, `it`, `it` |
| [ProjectsPage.test](modules/ProjectsPage.test.md) | `projectServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `planningInputServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md) | `api = hoisted`, `mock`, `it`, `it` |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | `adminAccessMock = hoisted`, `mock`, `emailMock = hoisted`, `mock`, `healthMock = hoisted`, `mock`, `calendarServiceMock = hoisted`, `planningMock = hoisted`, `mock`, `mock`, `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `verifyKey = hoisted`, `mock`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.test](modules/SettingsPage.test.md) | `themeStoreMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [SettingsPage](modules/SettingsPage.md) | `SETTINGS_SECTIONS = flatMap` |
| [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md) | `verifyKey = hoisted`, `mock`, `{ field, selfLockingField } = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.board.test](modules/TasksPage.board.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md) | `api = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.test](modules/TasksPage.test.md) | `iterationServiceMock = hoisted`, `workScopeMock = hoisted`, `savedViewServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe`, `passStyles = Map`, `describe` |
| [TeamPage.test](modules/TeamPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TeamPage.transport.test](modules/TeamPage.transport.test.md) | `services = hoisted`, `mock`, `mock`, `describe` |
| [TriagePage.test](modules/TriagePage.test.md) | `api = hoisted`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [destinationEmptyStates.test](modules/destinationEmptyStates.test.md) | `beforeEach`, `afterEach`, `describe` |
| [agentService.test](modules/agentService.test.md) | `mock`, `mockedApi = mocked`, `describe` |
| [api](modules/api.md) | `api = create`, `use`, `use` |
| [planningInputService.test](modules/planningInputService.test.md) | `mock`, `beforeEach`, `it`, `it`, `it.each([
    { complete: false }, { resource_id: 8 }, { expected_revisions: { 1: 0 } },
    { expected_revisions: { 1: true } }, { expected_revisions: { '-1': 4 } }, { resource: { id: 8 } },
])` |
| [snapshotVersions.test](modules/snapshotVersions.test.md) | `mock`, `it` |
| [taskDependencyVersions.test](modules/taskDependencyVersions.test.md) | `mock`, `it` |
| [timeEntryService.test](modules/timeEntryService.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [iterationStore.test](modules/iterationStore.test.md) | `describe`, `describe`, `describe` |
| [iterationStore](modules/iterationStore.md) | `useIterationStore = assign` |
| [themeStore](modules/themeStore.md) | `useThemeStore = create<ThemeState>()` |
| [colorRoles.test](modules/colorRoles.test.md) | `css = readFileSync`, `describe` |
| [planning-masters.test](modules/planning-masters.test.md) | `planningMastersCss = readFileSync`, `agentTeamMasterSource = readFileSync`, `describe`, `describe` |
| [accessibilityInvariants.test](modules/accessibilityInvariants.test.md) | `afterEach`, `describe`, `BARE_ROUTES = Set`, `describe` |
| [ganttChrome.test](modules/ganttChrome.test.md) | `services = hoisted`, `mock`, `mock`, `it` |
| [lintRules.test](modules/lintRules.test.md) | `eslint = ESLint`, `describe` |
| [pageChrome.test](modules/pageChrome.test.md) | `afterEach`, `describe` |
| [renderWithProviders.test](modules/renderWithProviders.test.md) | `describe` |
| [scopedPageRender.test](modules/scopedPageRender.test.md) | `describe` |
| [setup](modules/setup.md) | `afterEach` |
| [apiError.routing.test](modules/apiError.routing.test.md) | `describe` |
| [copyText.test](modules/copyText.test.md) | `describe` |
| [focusLifecycle.test](modules/focusLifecycle.test.md) | `describe` |
| [modelRouting.test](modules/modelRouting.test.md) | `describe` |
| [modelRouting](modules/modelRouting.md) | `ADVANCED_REASON_CODES = Set`, `INDEPENDENT_REASON_CODES = Set`, `STANDARD_REVIEW_REASON_CODES = Set` |
| [savedViewState.test](modules/savedViewState.test.md) | `describe` |
| [taskFilters.test](modules/taskFilters.test.md) | `describe`, `describe`, `describe`, `describe`, `describe` |
| [teamMemberLabels](modules/teamMemberLabels.md) | `t = bind` |
| [visibleWork.test](modules/visibleWork.test.md) | `it`, `it`, `it` |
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
| [select_backend_tests](modules/select_backend_tests.md) | `WIKI_DIR = PurePosixPath`, `TEST_ROOT = PurePosixPath`, `SHARED_FILES = frozenset`, `SHARED_NAMES = frozenset`, `ROOT_PACKAGES = frozenset`, `GENERIC_NAMES = frozenset`, `_TOKEN = re.compile` |
| [serve_disposable_oidc](modules/serve_disposable_oidc.md) | `url = assert_safe_test_database_url`, `issuer = os.environ.get`, `key = rsa.generate_private_key`, `jwk = json.loads`, `jwk['kid'] = 'disposable-key'`, `app = FastAPI` |
| [test_apt_runtime](modules/test_apt_runtime.md) | `sys.path.insert` |
| [test_check_markdown_links](modules/test_check_markdown_links.md) | `sys.path.insert` |
| [test_ci_runtime](modules/test_ci_runtime.md) | `sys.path.insert` |
| [test_classify_change_scope](modules/test_classify_change_scope.md) | `sys.path.insert` |
| [test_native_runtimes](modules/test_native_runtimes.md) | `sys.path.insert` |
| [test_select_backend_tests](modules/test_select_backend_tests.md) | `sys.path.insert` |
| [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md) | `sys.path.insert` |
| [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md) | `WIKI_DIRECTORY = Path` |
| [collect](modules/collect.md) | `sys.path.insert` |
| [compare](modules/compare.md) | `sys.path.insert` |
| [finalize](modules/finalize.md) | `sys.path.insert` |
| [qualify](modules/qualify.md) | `sys.path.insert`, `IMAGE_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `RUN_GATES = frozenset`, `REPORT_GATES = frozenset`, `SHA256_PATTERN = re.compile` |
| [resilience](modules/resilience.md) | `sys.path.insert` |
| [run](modules/run.md) | `sys.path.insert`, `RETRYABLE_STATUSES = frozenset` |
| [seal](modules/seal.md) | `sys.path.insert` |
| [seed](modules/seed.md) | `sys.path.insert` |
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
| `create_outbound_webhook_target` | factory | [outbound_webhooks](modules/outbound_webhooks.md) |
| `create_plan_share` | factory | [plan_shares](modules/plan_shares.md) |
| `create_initiative` | factory | [projects](modules/projects.md) |
| `create_project` | factory | [projects](modules/projects.md) |
| `create_project_milestone` | factory | [projects](modules/projects.md) |
| `create_project_release` | factory | [projects](modules/projects.md) |
| `create_project_update` | factory | [projects](modules/projects.md) |
| `create_request_source_link` | factory | [request_sources](modules/request_sources.md) |
| `create_saved_view` | factory | [saved_views](modules/saved_views.md) |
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
| `create_lanes` | factory | [test_iteration_dispatch](modules/test_iteration_dispatch.md) |
| `setup` | wiring | [test_iteration_publish](modules/test_iteration_publish.md) |
| `create_empty_project_as_owner` | factory | [test_managed_authority](modules/test_managed_authority.md) |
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
