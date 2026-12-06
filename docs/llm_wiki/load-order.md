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
85. [20261206_0048_model_cards](modules/20261206_0048_model_cards.md)
86. [query_limits](modules/query_limits.md)
87. [refusal_next_steps](modules/refusal_next_steps.md)
88. [runtime_telemetry](modules/runtime_telemetry.md)
89. [database_runtime](modules/database_runtime.md)
90. [app_maintenance](modules/app_maintenance.md)
91. [mutation_versions](modules/mutation_versions.md)
92. [schemas_agent_connect](modules/schemas_agent_connect.md)
93. [schemas_agent_planning](modules/schemas_agent_planning.md)
94. [agent_skill_bundle](modules/agent_skill_bundle.md)
95. [agent_team_setup](modules/agent_team_setup.md)
96. [schemas_autonomy](modules/schemas_autonomy.md)
97. [schemas_common](modules/schemas_common.md)
98. [schemas_delivery_dependency](modules/schemas_delivery_dependency.md)
99. [delivery_metrics](modules/delivery_metrics.md)
100. [schemas_execution_usage](modules/schemas_execution_usage.md)
101. [import_review](modules/import_review.md)
102. [schemas_intake](modules/schemas_intake.md)
103. [schemas_label](modules/schemas_label.md)
104. [schemas_maintenance](modules/schemas_maintenance.md)
105. [manual_provenance](modules/manual_provenance.md)
106. [schemas_plan_share](modules/schemas_plan_share.md)
107. [planning_inputs](modules/planning_inputs.md)
108. [schemas_calendar](modules/schemas_calendar.md)
109. [schemas_review_evidence](modules/schemas_review_evidence.md)
110. [schemas_saved_view](modules/schemas_saved_view.md)
111. [schemas_scheduling_rules](modules/schemas_scheduling_rules.md)
112. [schemas_session](modules/schemas_session.md)
113. [snapshot](modules/snapshot.md)
114. [schemas_system_settings](modules/schemas_system_settings.md)
115. [schemas_email_settings](modules/schemas_email_settings.md)
116. [schemas_task_domain](modules/schemas_task_domain.md)
117. [schemas_task_replacement](modules/schemas_task_replacement.md)
118. [task_routing](modules/task_routing.md)
119. [schemas_task_brief](modules/schemas_task_brief.md)
120. [schemas_llm](modules/schemas_llm.md)
121. [schemas_team](modules/schemas_team.md)
122. [schemas_template](modules/schemas_template.md)
123. [schemas_time_entry](modules/schemas_time_entry.md)
124. [time_report](modules/time_report.md)
125. [schemas_work_metrics](modules/schemas_work_metrics.md)
126. [schemas_iteration](modules/schemas_iteration.md)
127. [schemas_project](modules/schemas_project.md)
128. [schemas_release](modules/schemas_release.md)
129. [security](modules/security.md)
130. [server_features](modules/server_features.md)
131. [agent_routing_policy](modules/agent_routing_policy.md)
132. [agent_routing](modules/agent_routing.md)
133. [schemas_model_card](modules/schemas_model_card.md)
134. [schemas_routing_calibration](modules/schemas_routing_calibration.md)
135. [schemas_routing_qualification](modules/schemas_routing_qualification.md)
136. [agent_routing_rollout](modules/agent_routing_rollout.md)
137. [agent_skill_bundle_service](modules/agent_skill_bundle_service.md)
138. [routers_agent_connect](modules/routers_agent_connect.md)
139. [agent_team_credentials](modules/agent_team_credentials.md)
140. [bounded_scope_reads](modules/bounded_scope_reads.md)
141. [import_review_service](modules/import_review_service.md)
142. [language_service](modules/language_service.md)
143. [plan_checkpoints](modules/plan_checkpoints.md)
144. [planning_input_context](modules/planning_input_context.md)
145. [planning_issues](modules/planning_issues.md)
146. [scheduling_rules_service](modules/scheduling_rules_service.md)
147. [upgrade_service](modules/upgrade_service.md)
148. [upgrade](modules/upgrade.md)
149. [settings_read](modules/settings_read.md)
150. [routers_scheduling_rules](modules/routers_scheduling_rules.md)
151. [sql_semantics](modules/sql_semantics.md)
152. [exceptions](modules/exceptions.md)
153. [github_links](modules/github_links.md)
154. [schemas_github](modules/schemas_github.md)
155. [text_similarity](modules/text_similarity.md)
156. [time](modules/time.md)
157. [observability](modules/observability.md)
158. [app_database](modules/app_database.md)
159. [models_autonomy](modules/models_autonomy.md)
160. [models_calendar](modules/models_calendar.md)
161. [models_capacity](modules/models_capacity.md)
162. [models_database_migration](modules/models_database_migration.md)
163. [models_delivery_dependency](modules/models_delivery_dependency.md)
164. [models_discussion](modules/models_discussion.md)
165. [models_execution_usage](modules/models_execution_usage.md)
166. [models_external_link](modules/models_external_link.md)
167. [models_github](modules/models_github.md)
168. [models_identity](modules/models_identity.md)
169. [models_iteration](modules/models_iteration.md)
170. [models_label](modules/models_label.md)
171. [models_maintenance](modules/models_maintenance.md)
172. [native_connection](modules/native_connection.md)
173. [models_outbound_webhook](modules/models_outbound_webhook.md)
174. [models_plan_share](modules/models_plan_share.md)
175. [models_release](modules/models_release.md)
176. [models_project](modules/models_project.md)
177. [models_request_source](modules/models_request_source.md)
178. [models_routing_calibration](modules/models_routing_calibration.md)
179. [models_routing_qualification](modules/models_routing_qualification.md)
180. [models_runtime_observation](modules/models_runtime_observation.md)
181. [models_saved_view](modules/models_saved_view.md)
182. [models_system_settings](modules/models_system_settings.md)
183. [models_task](modules/models_task.md)
184. [recovery](modules/recovery.md)
185. [models_task_brief](modules/models_task_brief.md)
186. [task_merge_approval](modules/task_merge_approval.md)
187. [models_task_postponement](modules/models_task_postponement.md)
188. [models_task_replacement](modules/models_task_replacement.md)
189. [task_status_log](modules/task_status_log.md)
190. [team_member](modules/team_member.md)
191. [models_agent](modules/models_agent.md)
192. [delivery_observation](modules/delivery_observation.md)
193. [models_model_card](modules/models_model_card.md)
194. [task_acceptance](modules/task_acceptance.md)
195. [models_template](modules/models_template.md)
196. [models_time_entry](modules/models_time_entry.md)
197. [models_triage](modules/models_triage.md)
198. [user_session](modules/user_session.md)
199. [models___init__](modules/models___init__.md)
200. [catalog](modules/catalog.md)
201. [database_migration_canonical](modules/database_migration_canonical.md)
202. [source](modules/source.md)
203. [transfer](modules/transfer.md)
204. [cli_database_migration](modules/cli_database_migration.md)
205. [database_migration___init__](modules/database_migration___init__.md)
206. [migrations_env](modules/migrations_env.md)
207. [agent_profile_catalog_service](modules/agent_profile_catalog_service.md)
208. [calendar_rules](modules/calendar_rules.md)
209. [calendar_service](modules/calendar_service.md)
210. [calendars](modules/calendars.md)
211. [capacity_adjustments](modules/capacity_adjustments.md)
212. [capacity_service](modules/capacity_service.md)
213. [routers_capacity](modules/routers_capacity.md)
214. [delivery_dependency_service](modules/delivery_dependency_service.md)
215. [delivery_merge_gate](modules/delivery_merge_gate.md)
216. [delivery_metrics_service](modules/delivery_metrics_service.md)
217. [dependency_order](modules/dependency_order.md)
218. [discussion_service](modules/discussion_service.md)
219. [execution_planning_window](modules/execution_planning_window.md)
220. [allocation_removal](modules/allocation_removal.md)
221. [identity_service](modules/identity_service.md)
222. [import_planning_service](modules/import_planning_service.md)
223. [iteration_date_move](modules/iteration_date_move.md)
224. [iteration_service](modules/iteration_service.md)
225. [iterations](modules/iterations.md)
226. [label_service](modules/label_service.md)
227. [labels](modules/labels.md)
228. [manual_provenance_service](modules/manual_provenance_service.md)
229. [native_session_service](modules/native_session_service.md)
230. [release_deployment_service](modules/release_deployment_service.md)
231. [saved_view_service](modules/saved_view_service.md)
232. [session_service](modules/session_service.md)
233. [http_authority](modules/http_authority.md)
234. [routers_identity](modules/routers_identity.md)
235. [saved_views](modules/saved_views.md)
236. [routers_session](modules/routers_session.md)
237. [task_context_revision_service](modules/task_context_revision_service.md)
238. [task_display_state](modules/task_display_state.md)
239. [task_hierarchy_service](modules/task_hierarchy_service.md)
240. [task_postponement_service](modules/task_postponement_service.md)
241. [task_reactivation_service](modules/task_reactivation_service.md)
242. [task_recovery_service](modules/task_recovery_service.md)
243. [task_review_projection](modules/task_review_projection.md)
244. [task_brief_service](modules/task_brief_service.md)
245. [task_domain_service](modules/task_domain_service.md)
246. [task_replacement_service](modules/task_replacement_service.md)
247. [task_root_blocker_service](modules/task_root_blocker_service.md)
248. [task_routing_service](modules/task_routing_service.md)
249. [task_timeline_service](modules/task_timeline_service.md)
250. [team_service](modules/team_service.md)
251. [routers_team](modules/routers_team.md)
252. [assignee_recommendation_service](modules/assignee_recommendation_service.md)
253. [snapshot_service](modules/snapshot_service.md)
254. [plan_share_service](modules/plan_share_service.md)
255. [plan_shares](modules/plan_shares.md)
256. [template_service](modules/template_service.md)
257. [templates](modules/templates.md)
258. [time_entry_service](modules/time_entry_service.md)
259. [time_report_service](modules/time_report_service.md)
260. [services_work_metrics](modules/services_work_metrics.md)
261. [capacity_transfers](modules/capacity_transfers.md)
262. [import_parser](modules/import_parser.md)
263. [url_policy](modules/url_policy.md)
264. [schemas_external_link](modules/schemas_external_link.md)
265. [schemas_outbound_webhook](modules/schemas_outbound_webhook.md)
266. [schemas_request_source](modules/schemas_request_source.md)
267. [review_provenance](modules/review_provenance.md)
268. [system_settings_service](modules/system_settings_service.md)
269. [routers_system_settings](modules/routers_system_settings.md)
270. [email_settings_service](modules/email_settings_service.md)
271. [routers_email_settings](modules/routers_email_settings.md)
272. [notification_service](modules/notification_service.md)
273. [outbound_webhook_service](modules/outbound_webhook_service.md)
274. [worker](modules/worker.md)
275. [outbound_webhooks](modules/outbound_webhooks.md)
276. [external_link_service](modules/external_link_service.md)
277. [github_status_service](modules/github_status_service.md)
278. [github_reconciliation_service](modules/github_reconciliation_service.md)
279. [request_source_service](modules/request_source_service.md)
280. [request_sources](modules/request_sources.md)
281. [project_service](modules/project_service.md)
282. [task_status_service](modules/task_status_service.md)
283. [source_link_policy](modules/source_link_policy.md)
284. [schemas_task](modules/schemas_task.md)
285. [schemas_gantt](modules/schemas_gantt.md)
286. [schemas_task_postponement](modules/schemas_task_postponement.md)
287. [task_detail](modules/task_detail.md)
288. [schemas_triage](modules/schemas_triage.md)
289. [schemas___init__](modules/schemas___init__.md)
290. [schemas_agent](modules/schemas_agent.md)
291. [agent_run_read](modules/agent_run_read.md)
292. [schemas_runtime_observation](modules/schemas_runtime_observation.md)
293. [agent_readiness](modules/agent_readiness.md)
294. [agent_definition_gaps](modules/agent_definition_gaps.md)
295. [llm_service](modules/llm_service.md)
296. [merge_approval_service](modules/merge_approval_service.md)
297. [runtime_observation_service](modules/runtime_observation_service.md)
298. [task_detail_service](modules/task_detail_service.md)
299. [task_import_service](modules/task_import_service.md)
300. [task_service](modules/task_service.md)
301. [export](modules/export.md)
302. [snapshots](modules/snapshots.md)
303. [agent_routing_observability](modules/agent_routing_observability.md)
304. [agent_service](modules/agent_service.md)
305. [iteration_publish](modules/iteration_publish.md)
306. [iteration_dispatch](modules/iteration_dispatch.md)
307. [iteration_release](modules/iteration_release.md)
308. [iteration_review](modules/iteration_review.md)
309. [iteration_supervisor](modules/iteration_supervisor.md)
310. [agent_skill_bundles](modules/agent_skill_bundles.md)
311. [agent_model_catalog_service](modules/agent_model_catalog_service.md)
312. [agent_routing_service](modules/agent_routing_service.md)
313. [agent_team_setup_service](modules/agent_team_setup_service.md)
314. [autonomy_work_package_service](modules/autonomy_work_package_service.md)
315. [backlog_snapshot_service](modules/backlog_snapshot_service.md)
316. [execution_reconciliation](modules/execution_reconciliation.md)
317. [execution_usage_service](modules/execution_usage_service.md)
318. [routers_task_domain](modules/routers_task_domain.md)
319. [delivery_dependencies](modules/delivery_dependencies.md)
320. [routers_discussion](modules/routers_discussion.md)
321. [time_entries](modules/time_entries.md)
322. [agent_run_read_service](modules/agent_run_read_service.md)
323. [github_status_automation_service](modules/github_status_automation_service.md)
324. [hierarchy_repair_service](modules/hierarchy_repair_service.md)
325. [maintenance_window_service](modules/maintenance_window_service.md)
326. [maintenance_windows](modules/maintenance_windows.md)
327. [model_card_service](modules/model_card_service.md)
328. [release_service](modules/release_service.md)
329. [projects](modules/projects.md)
330. [project_github_repository_service](modules/project_github_repository_service.md)
331. [services_review_evidence](modules/services_review_evidence.md)
332. [routing_qualification_key_service](modules/routing_qualification_key_service.md)
333. [routing_calibration_contract_service](modules/routing_calibration_contract_service.md)
334. [scheduler_service](modules/scheduler_service.md)
335. [routers_gantt](modules/routers_gantt.md)
336. [routers_llm](modules/routers_llm.md)
337. [agent_planning_service](modules/agent_planning_service.md)
338. [planning_window_reconciliation](modules/planning_window_reconciliation.md)
339. [retained_planning_output](modules/retained_planning_output.md)
340. [triage_service](modules/triage_service.md)
341. [routers_triage](modules/routers_triage.md)
342. [agent_work_service](modules/agent_work_service.md)
343. [mcp_agent_tools](modules/mcp_agent_tools.md)
344. [mcp_server](modules/mcp_server.md)
345. [routers_agent](modules/routers_agent.md)
346. [routers_agent_planning](modules/routers_agent_planning.md)
347. [agent_catalog](modules/agent_catalog.md)
348. [github_webhook_service](modules/github_webhook_service.md)
349. [routers_github](modules/routers_github.md)
350. [task_bulk_operation_service](modules/task_bulk_operation_service.md)
351. [tasks](modules/tasks.md)
352. [web_intake_service](modules/web_intake_service.md)
353. [routers_intake](modules/routers_intake.md)
354. [app_main](modules/app_main.md)
355. [routers___init__](modules/routers___init__.md)
356. [test_autonomy_foundation](modules/test_autonomy_foundation.md)
357. [test_autonomy_migrations](modules/test_autonomy_migrations.md)
358. [test_server_acceptance](modules/test_server_acceptance.md)
359. [test_acceptance_artifacts](modules/test_acceptance_artifacts.md)
360. [test_work_package_service](modules/test_work_package_service.md)
361. [test_database_configuration](modules/test_database_configuration.md)
362. [test_deployment_topology](modules/test_deployment_topology.md)
363. [test_observability](modules/test_observability.md)
364. [test_postgresql_documentation](modules/test_postgresql_documentation.md)
365. [test_query_boundaries](modules/test_query_boundaries.md)
366. [test_runtime_policy](modules/test_runtime_policy.md)
367. [test_schema_behavior](modules/test_schema_behavior.md)
368. [test_wal_archive_retention](modules/test_wal_archive_retention.md)
369. [test_cutover_evidence](modules/test_cutover_evidence.md)
370. [test_documentation_boundary](modules/test_documentation_boundary.md)
371. [test_postgresql_closeout](modules/test_postgresql_closeout.md)
372. [test_postgresql_transfer](modules/test_postgresql_transfer.md)
373. [test_source_preflight](modules/test_source_preflight.md)
374. [test_transfer_catalog](modules/test_transfer_catalog.md)
375. [postgresql_migrations_env](modules/postgresql_migrations_env.md)
376. [0001_wave0_probe](modules/0001_wave0_probe.md)
377. [test_catalog_effort_migration](modules/test_catalog_effort_migration.md)
378. [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md)
379. [test_initial_schema](modules/test_initial_schema.md)
380. [test_model_cards_migration](modules/test_model_cards_migration.md)
381. [test_project_github_repositories_migration](modules/test_project_github_repositories_migration.md)
382. [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md)
383. [test_release_deployment_migration](modules/test_release_deployment_migration.md)
384. [test_release_move_archive_migration](modules/test_release_move_archive_migration.md)
385. [test_review_record_kind_migration](modules/test_review_record_kind_migration.md)
386. [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md)
387. [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md)
388. [test_run_harness_session_migration](modules/test_run_harness_session_migration.md)
389. [test_runtime_identity_migration](modules/test_runtime_identity_migration.md)
390. [test_task_postponement_migration](modules/test_task_postponement_migration.md)
391. [test_task_replacement_migration](modules/test_task_replacement_migration.md)
392. [test_task_supersession_migration](modules/test_task_supersession_migration.md)
393. [test_android_cleanup](modules/test_android_cleanup.md)
394. [test_load_seed_postgresql](modules/test_load_seed_postgresql.md)
395. [test_load_tooling](modules/test_load_tooling.md)
396. [test_local_baseline](modules/test_local_baseline.md)
397. [test_routing_evidence](modules/test_routing_evidence.md)
398. [support_database](modules/support_database.md)
399. [database_shards](modules/database_shards.md)
400. [delivery](modules/delivery.md)
401. [factories](modules/factories.md)
402. [faults](modules/faults.md)
403. [iteration_cli_child](modules/iteration_cli_child.md)
404. [legacy_iteration](modules/legacy_iteration.md)
405. [test_allocation_identity](modules/test_allocation_identity.md)
406. [test_annual_calendar_migration](modules/test_annual_calendar_migration.md)
407. [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md)
408. [test_profile_identity](modules/test_profile_identity.md)
409. [merge](modules/merge.md)
410. [runtime_peer](modules/runtime_peer.md)
411. [schema](modules/schema.md)
412. [support___init__](modules/support___init__.md)
413. [conftest](modules/conftest.md)
414. [test_postgresql_concurrency](modules/test_postgresql_concurrency.md)
415. [test_postgresql_migrations](modules/test_postgresql_migrations.md)
416. [test_project_identity](modules/test_project_identity.md)
417. [test_project_identity_scope](modules/test_project_identity_scope.md)
418. [test_populated_history_migration](modules/test_populated_history_migration.md)
419. [test_sqlite_migrations](modules/test_sqlite_migrations.md)
420. [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md)
421. [transactions](modules/transactions.md)
422. [test_agent_blocker_reason](modules/test_agent_blocker_reason.md)
423. [test_agent_key_delivery](modules/test_agent_key_delivery.md)
424. [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md)
425. [test_agent_routing_contract](modules/test_agent_routing_contract.md)
426. [test_agent_routing_data](modules/test_agent_routing_data.md)
427. [test_agent_routing_harness](modules/test_agent_routing_harness.md)
428. [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md)
429. [test_agent_routing_migrations](modules/test_agent_routing_migrations.md)
430. [test_agent_routing_observability](modules/test_agent_routing_observability.md)
431. [test_agent_routing_rollout](modules/test_agent_routing_rollout.md)
432. [test_agent_routing_service](modules/test_agent_routing_service.md)
433. [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md)
434. [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md)
435. [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md)
436. [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md)
437. [test_agent_team_catalog](modules/test_agent_team_catalog.md)
438. [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md)
439. [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md)
440. [test_authority_migrations](modules/test_authority_migrations.md)
441. [test_capacity_contract](modules/test_capacity_contract.md)
442. [test_client_contract](modules/test_client_contract.md)
443. [test_database_harness](modules/test_database_harness.md)
444. [test_delivery_scenarios](modules/test_delivery_scenarios.md)
445. [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md)
446. [test_agent_discovery_report](modules/test_agent_discovery_report.md)
447. [test_agent_team_setup](modules/test_agent_team_setup.md)
448. [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md)
449. [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md)
450. [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md)
451. [test_analytics_scopes](modules/test_analytics_scopes.md)
452. [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md)
453. [test_delivery_dependencies](modules/test_delivery_dependencies.md)
454. [test_dependency_date_cascade](modules/test_dependency_date_cascade.md)
455. [test_deployment_configuration](modules/test_deployment_configuration.md)
456. [test_deployment_record](modules/test_deployment_record.md)
457. [test_effective_deferral](modules/test_effective_deferral.md)
458. [test_execution_usage](modules/test_execution_usage.md)
459. [test_execution_working_dates](modules/test_execution_working_dates.md)
460. [test_gantt_iteration_project](modules/test_gantt_iteration_project.md)
461. [test_github_reconciliation](modules/test_github_reconciliation.md)
462. [test_github_closure_concurrency](modules/test_github_closure_concurrency.md)
463. [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md)
464. [test_github_release_publication](modules/test_github_release_publication.md)
465. [test_harness_session_metadata](modules/test_harness_session_metadata.md)
466. [test_intake_source_link](modules/test_intake_source_link.md)
467. [test_iteration_hooks](modules/test_iteration_hooks.md)
468. [test_iteration_profiles](modules/test_iteration_profiles.md)
469. [test_iteration_publish](modules/test_iteration_publish.md)
470. [test_iteration_release](modules/test_iteration_release.md)
471. [test_iteration_review](modules/test_iteration_review.md)
472. [test_iteration_supervisor](modules/test_iteration_supervisor.md)
473. [test_iteration_supervisor_prerequisites](modules/test_iteration_supervisor_prerequisites.md)
474. [test_iteration_watch](modules/test_iteration_watch.md)
475. [test_managed_authority](modules/test_managed_authority.md)
476. [test_allocation_recovery](modules/test_allocation_recovery.md)
477. [test_assignment_paging](modules/test_assignment_paging.md)
478. [test_bounded_task_policy](modules/test_bounded_task_policy.md)
479. [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md)
480. [test_identity_lifecycle](modules/test_identity_lifecycle.md)
481. [test_managed_worker_discovery](modules/test_managed_worker_discovery.md)
482. [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md)
483. [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md)
484. [test_metric_matches](modules/test_metric_matches.md)
485. [test_mobile_contract](modules/test_mobile_contract.md)
486. [test_model_cards](modules/test_model_cards.md)
487. [test_model_cards_rules](modules/test_model_cards_rules.md)
488. [test_mutation_versions](modules/test_mutation_versions.md)
489. [test_native_connections](modules/test_native_connections.md)
490. [test_observer_sessions](modules/test_observer_sessions.md)
491. [test_agdash_link_provider](modules/test_agdash_link_provider.md)
492. [test_owner_override_acceptance](modules/test_owner_override_acceptance.md)
493. [test_person_assignment_reads](modules/test_person_assignment_reads.md)
494. [test_person_run_reads](modules/test_person_run_reads.md)
495. [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md)
496. [test_plan_checkpoints](modules/test_plan_checkpoints.md)
497. [test_plan_import_dry_run](modules/test_plan_import_dry_run.md)
498. [test_plan_shares](modules/test_plan_shares.md)
499. [test_planning_input_context](modules/test_planning_input_context.md)
500. [test_planning_issues](modules/test_planning_issues.md)
501. [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md)
502. [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md)
503. [test_postponement_agent_tools](modules/test_postponement_agent_tools.md)
504. [test_process_roles](modules/test_process_roles.md)
505. [test_profile_capacity](modules/test_profile_capacity.md)
506. [test_agent_definition_gaps](modules/test_agent_definition_gaps.md)
507. [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md)
508. [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md)
509. [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md)
510. [test_project_review_policy](modules/test_project_review_policy.md)
511. [test_project_working_timezone](modules/test_project_working_timezone.md)
512. [test_readiness_detail](modules/test_readiness_detail.md)
513. [test_record_release_deployment](modules/test_record_release_deployment.md)
514. [test_refusal_next_steps](modules/test_refusal_next_steps.md)
515. [test_rehearsal_ownership](modules/test_rehearsal_ownership.md)
516. [test_release_deployments](modules/test_release_deployments.md)
517. [test_release_move_archive](modules/test_release_move_archive.md)
518. [test_review_harness_sessions](modules/test_review_harness_sessions.md)
519. [test_role_guidance_walkthrough](modules/test_role_guidance_walkthrough.md)
520. [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md)
521. [test_routing_qualification_keys](modules/test_routing_qualification_keys.md)
522. [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md)
523. [test_run_harness_sessions](modules/test_run_harness_sessions.md)
524. [test_runner_lifecycle](modules/test_runner_lifecycle.md)
525. [test_runtime_boundaries](modules/test_runtime_boundaries.md)
526. [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md)
527. [test_runtime_observations](modules/test_runtime_observations.md)
528. [test_saved_dependency_order](modules/test_saved_dependency_order.md)
529. [test_saved_view_service](modules/test_saved_view_service.md)
530. [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md)
531. [test_iteration_dispatch](modules/test_iteration_dispatch.md)
532. [test_iteration_dispatch_merge_prerequisites](modules/test_iteration_dispatch_merge_prerequisites.md)
533. [test_maintenance_window](modules/test_maintenance_window.md)
534. [test_schedule_refusal_explanation](modules/test_schedule_refusal_explanation.md)
535. [test_scheduler_dependencies](modules/test_scheduler_dependencies.md)
536. [test_schedule_working_date](modules/test_schedule_working_date.md)
537. [test_scheduler_free_days](modules/test_scheduler_free_days.md)
538. [test_server_features](modules/test_server_features.md)
539. [test_settings_read_access](modules/test_settings_read_access.md)
540. [test_shared_member_revisions](modules/test_shared_member_revisions.md)
541. [test_shared_profile_revisions](modules/test_shared_profile_revisions.md)
542. [test_strict_caller_matrix](modules/test_strict_caller_matrix.md)
543. [test_task_domain](modules/test_task_domain.md)
544. [test_acceptance_attribution](modules/test_acceptance_attribution.md)
545. [test_delivery_metrics](modules/test_delivery_metrics.md)
546. [test_human_work_queries](modules/test_human_work_queries.md)
547. [test_task_discussion](modules/test_task_discussion.md)
548. [test_task_domain_integrity](modules/test_task_domain_integrity.md)
549. [test_task_domain_migrations](modules/test_task_domain_migrations.md)
550. [test_task_pagination](modules/test_task_pagination.md)
551. [test_task_postponement](modules/test_task_postponement.md)
552. [test_planning_read_models](modules/test_planning_read_models.md)
553. [test_task_reactivation](modules/test_task_reactivation.md)
554. [test_task_root_blocker](modules/test_task_root_blocker.md)
555. [test_task_routing_consistency](modules/test_task_routing_consistency.md)
556. [test_task_supersession](modules/test_task_supersession.md)
557. [test_team_member_agent_connected](modules/test_team_member_agent_connected.md)
558. [test_task_assignee_kind](modules/test_task_assignee_kind.md)
559. [test_team_pm_dispatch](modules/test_team_pm_dispatch.md)
560. [test_review_provenance](modules/test_review_provenance.md)
561. [test_capacity_adjustments](modules/test_capacity_adjustments.md)
562. [test_capacity_transfers](modules/test_capacity_transfers.md)
563. [test_current_workload_transport](modules/test_current_workload_transport.md)
564. [test_iteration_date_move](modules/test_iteration_date_move.md)
565. [test_iteration_closure](modules/test_iteration_closure.md)
566. [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
567. [test_routing_preview_focus](modules/test_routing_preview_focus.md)
568. [test_routing_preview_size](modules/test_routing_preview_size.md)
569. [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md)
570. [test_team_pm_recovery](modules/test_team_pm_recovery.md)
571. [test_execution_reconciliation](modules/test_execution_reconciliation.md)
572. [test_release_disconnected_work](modules/test_release_disconnected_work.md)
573. [test_review_provenance_transports](modules/test_review_provenance_transports.md)
574. [test_delivery_merge_gate](modules/test_delivery_merge_gate.md)
575. [test_execution_planning_window](modules/test_execution_planning_window.md)
576. [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md)
577. [test_manual_provenance_record](modules/test_manual_provenance_record.md)
578. [test_manual_review_provenance](modules/test_manual_review_provenance.md)
579. [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md)
580. [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md)
581. [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md)
582. [test_release_review_verdicts](modules/test_release_review_verdicts.md)
583. [test_shadow_review_independence](modules/test_shadow_review_independence.md)
584. [test_strict_delivery_evidence](modules/test_strict_delivery_evidence.md)
585. [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md)
586. [test_task_replacement](modules/test_task_replacement.md)
587. [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md)
588. [test_team_topology_read](modules/test_team_topology_read.md)
589. [test_terminal_task_states](modules/test_terminal_task_states.md)
590. [test_time_entries](modules/test_time_entries.md)
591. [test_time_reports](modules/test_time_reports.md)
592. [test_unscheduled_tasks](modules/test_unscheduled_tasks.md)
593. [test_unused_allocation](modules/test_unused_allocation.md)
594. [test_verification_preview_history](modules/test_verification_preview_history.md)
595. [test_verifier_presence](modules/test_verifier_presence.md)
596. [test_work_correctness](modules/test_work_correctness.md)
597. [test_work_delivery_links](modules/test_work_delivery_links.md)
598. [test_workflow_vocabulary](modules/test_workflow_vocabulary.md)
599. [role_lifecycle_example](modules/role_lifecycle_example.md)
600. [single-page-toolbar](modules/single-page-toolbar.md)
601. [eslint.config](modules/eslint.config.md)
602. [check-bundle-budget](modules/check-bundle-budget.md)
603. [check-query-feedback](modules/check-query-feedback.md)
604. [check-tailwind-classes](modules/check-tailwind-classes.md)
605. [check-task-selection-layout](modules/check-task-selection-layout.md)
606. [find-unread-i18n-keys](modules/find-unread-i18n-keys.md)
607. [find-unused-exports](modules/find-unused-exports.md)
608. [adminUnlockOwnership.test](modules/adminUnlockOwnership.test.md)
609. [Checkbox](modules/Checkbox.md)
610. [CollapsibleSection](modules/CollapsibleSection.md)
611. [DisabledReason](modules/DisabledReason.md)
612. [Input](modules/Input.md)
613. [Input.test](modules/Input.test.md)
614. [Select](modules/Select.md)
615. [Textarea](modules/Textarea.md)
616. [buttonStyles](modules/buttonStyles.md)
617. [Button](modules/Button.md)
618. [AdminUnlockButton](modules/AdminUnlockButton.md)
619. [Button.test](modules/Button.test.md)
620. [ButtonLink](modules/ButtonLink.md)
621. [ButtonLink.test](modules/ButtonLink.test.md)
622. [dialogLayer](modules/dialogLayer.md)
623. [FullscreenWorkspace](modules/FullscreenWorkspace.md)
624. [Modal](modules/Modal.md)
625. [ConfirmDialog](modules/ConfirmDialog.md)
626. [formControlLabels.test](modules/formControlLabels.test.md)
627. [iconButtonTooltips.test](modules/iconButtonTooltips.test.md)
628. [leaveGuardBypass](modules/leaveGuardBypass.md)
629. [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md)
630. [useConfirmDialog](modules/useConfirmDialog.md)
631. [LiveWindowStatus](modules/LiveWindowStatus.md)
632. [WorkFreshness](modules/WorkFreshness.md)
633. [toast](modules/toast.md)
634. [ToastProvider](modules/ToastProvider.md)
635. [ToastProvider.test](modules/ToastProvider.test.md)
636. [unscheduledReason](modules/unscheduledReason.md)
637. [UnscheduledTasks](modules/UnscheduledTasks.md)
638. [AnnualCalendarFields](modules/AnnualCalendarFields.md)
639. [LabelChip](modules/LabelChip.md)
640. [BrandMark](modules/BrandMark.md)
641. [ScopePicker](modules/ScopePicker.md)
642. [commandMenuEvents](modules/commandMenuEvents.md)
643. [setupGuideEvents](modules/setupGuideEvents.md)
644. [ProjectIterationsTab](modules/ProjectIterationsTab.md)
645. [projectPortfolio](modules/projectPortfolio.md)
646. [AccessKeysSummary](modules/AccessKeysSummary.md)
647. [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md)
648. [ConstraintsPanel](modules/ConstraintsPanel.md)
649. [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md)
650. [SettingsUnsavedBar](modules/SettingsUnsavedBar.md)
651. [WithheldValuesNote](modules/WithheldValuesNote.md)
652. [protectedQueryKeys](modules/protectedQueryKeys.md)
653. [settingsFieldLabels](modules/settingsFieldLabels.md)
654. [sharedUnlock](modules/sharedUnlock.md)
655. [ReadOnlyFieldset](modules/ReadOnlyFieldset.md)
656. [AssigneeSelect](modules/AssigneeSelect.md)
657. [claimTime](modules/claimTime.md)
658. [RefusalNextStepNote](modules/RefusalNextStepNote.md)
659. [SortableTaskItem](modules/SortableTaskItem.md)
660. [TaskCreateSections](modules/TaskCreateSections.md)
661. [TaskViewOptions](modules/TaskViewOptions.md)
662. [taskDraftStorage](modules/taskDraftStorage.md)
663. [taskDraftStorage.test](modules/taskDraftStorage.test.md)
664. [taskRowValues](modules/taskRowValues.md)
665. [taskViewSession](modules/taskViewSession.md)
666. [useDraftDismissal](modules/useDraftDismissal.md)
667. [DraftDismissalDialog](modules/DraftDismissalDialog.md)
668. [useDraftDismissal.test](modules/useDraftDismissal.test.md)
669. [useTaskSelection](modules/useTaskSelection.md)
670. [AuditedChangeDialog](modules/AuditedChangeDialog.md)
671. [ConnectionState](modules/ConnectionState.md)
672. [auditedChange](modules/auditedChange.md)
673. [FilterBar](modules/FilterBar.md)
674. [InlineEmptyState](modules/InlineEmptyState.md)
675. [MasterProgress](modules/MasterProgress.md)
676. [MasterProgress.test](modules/MasterProgress.test.md)
677. [OverflowMenu](modules/OverflowMenu.md)
678. [PageLayout](modules/PageLayout.md)
679. [PageToolbar.layout.test](modules/PageToolbar.layout.test.md)
680. [PageToolbar](modules/PageToolbar.md)
681. [PageToolbar.test](modules/PageToolbar.test.md)
682. [SectionCard](modules/SectionCard.md)
683. [SegmentedControl](modules/SegmentedControl.md)
684. [Select.test](modules/Select.test.md)
685. [SlideOverDrawer](modules/SlideOverDrawer.md)
686. [StickyRail](modules/StickyRail.md)
687. [ViewSwitch](modules/ViewSwitch.md)
688. [index](modules/index.md)
689. [tone](modules/tone.md)
690. [projectStatusStyles](modules/projectStatusStyles.md)
691. [projectStatusStyles.test](modules/projectStatusStyles.test.md)
692. [Pill](modules/Pill.md)
693. [StatusSegmentStrip](modules/StatusSegmentStrip.md)
694. [tone.test](modules/tone.test.md)
695. [agentDispatch](modules/agentDispatch.md)
696. [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md)
697. [connectAgent](modules/connectAgent.md)
698. [directoryModel](modules/directoryModel.md)
699. [connectAgent.test](modules/connectAgent.test.md)
700. [manifestLocations](modules/manifestLocations.md)
701. [manifestLocations.test](modules/manifestLocations.test.md)
702. [agentTeamSetup_masters](modules/agentTeamSetup_masters.md)
703. [AgentTeamStepList](modules/AgentTeamStepList.md)
704. [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md)
705. [runtimeOfMember.test](modules/runtimeOfMember.test.md)
706. [statusScopes](modules/statusScopes.md)
707. [statusScopes.test](modules/statusScopes.test.md)
708. [firstRunSteps](modules/firstRunSteps.md)
709. [getStartedVisibility](modules/getStartedVisibility.md)
710. [sampleProject.fixture](modules/sampleProject.fixture.md)
711. [sampleProjectStore](modules/sampleProjectStore.md)
712. [setupReturn](modules/setupReturn.md)
713. [accountMenuRow](modules/accountMenuRow.md)
714. [credentialRemount](modules/credentialRemount.md)
715. [identityContext](modules/identityContext.md)
716. [useProjectEditAccess](modules/useProjectEditAccess.md)
717. [mutationFeedback](modules/mutationFeedback.md)
718. [overviewTaskThread](modules/overviewTaskThread.md)
719. [planningMasters_masters](modules/planningMasters_masters.md)
720. [planningMasters_masters.test](modules/planningMasters_masters.test.md)
721. [planningReturn](modules/planningReturn.md)
722. [planCheckpoints](modules/planCheckpoints.md)
723. [planCheckpoints.test](modules/planCheckpoints.test.md)
724. [planningTaskIssues](modules/planningTaskIssues.md)
725. [atRiskReasons](modules/atRiskReasons.md)
726. [AtRiskTaskReasons](modules/AtRiskTaskReasons.md)
727. [planningTaskIssues.test](modules/planningTaskIssues.test.md)
728. [scheduleEvidence](modules/scheduleEvidence.md)
729. [useIterationPanels](modules/useIterationPanels.md)
730. [scopeStore](modules/scopeStore.md)
731. [taskTransitions](modules/taskTransitions.md)
732. [taskTransitions.test](modules/taskTransitions.test.md)
733. [useLiveWindow](modules/useLiveWindow.md)
734. [workQueryFreshness](modules/workQueryFreshness.md)
735. [WorkRefreshStatus](modules/WorkRefreshStatus.md)
736. [workQueryFreshness.test](modules/workQueryFreshness.test.md)
737. [adminView](modules/adminView.md)
738. [agentTeamSetup.ru](modules/agentTeamSetup.ru.md)
739. [emptyStates](modules/emptyStates.md)
740. [emptyStates.test](modules/emptyStates.test.md)
741. [firstRun](modules/firstRun.md)
742. [landing.en](modules/landing.en.md)
743. [landing.ru](modules/landing.ru.md)
744. [literals.ru](modules/literals.ru.md)
745. [pagination](modules/pagination.md)
746. [plan.ru](modules/plan.ru.md)
747. [planSchedule](modules/planSchedule.md)
748. [planWork](modules/planWork.md)
749. [planningInputMessages](modules/planningInputMessages.md)
750. [surfaces.ru](modules/surfaces.ru.md)
751. [teamwork.en](modules/teamwork.en.md)
752. [teamwork.ru](modules/teamwork.ru.md)
753. [timeEntries](modules/timeEntries.md)
754. [resources.en](modules/resources.en.md)
755. [agentDispatch.test](modules/agentDispatch.test.md)
756. [englishNames.test](modules/englishNames.test.md)
757. [i18n](modules/i18n.md)
758. [settingsFieldLabels.test](modules/settingsFieldLabels.test.md)
759. [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md)
760. [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md)
761. [triageUtils](modules/triageUtils.md)
762. [StatusPill](modules/StatusPill.md)
763. [TriageToolbar](modules/TriageToolbar.md)
764. [dateLocale](modules/dateLocale.md)
765. [InteractiveCalendar](modules/InteractiveCalendar.md)
766. [formatsAndWording.test](modules/formatsAndWording.test.md)
767. [planWork.test](modules/planWork.test.md)
768. [resources.ru](modules/resources.ru.md)
769. [directoryModel.test](modules/directoryModel.test.md)
770. [i18n.test](modules/i18n.test.md)
771. [russianNames.test](modules/russianNames.test.md)
772. [schedulingDisplay](modules/schedulingDisplay.md)
773. [seedDisplay](modules/seedDisplay.md)
774. [SavedViewsControl](modules/SavedViewsControl.md)
775. [seedDisplay.test](modules/seedDisplay.test.md)
776. [workflowVocabulary.test](modules/workflowVocabulary.test.md)
777. [destinations](modules/destinations.md)
778. [legacyPaths](modules/legacyPaths.md)
779. [LegacyRedirect](modules/LegacyRedirect.md)
780. [CalendarRedirect.test](modules/CalendarRedirect.test.md)
781. [LegacyRedirect.test](modules/LegacyRedirect.test.md)
782. [legacyPaths.check.test](modules/legacyPaths.check.test.md)
783. [routeModules](modules/routeModules.md)
784. [DocumentMetadata](modules/DocumentMetadata.md)
785. [destinations.test](modules/destinations.test.md)
786. [helpContexts](modules/helpContexts.md)
787. [helpContexts.test](modules/helpContexts.test.md)
788. [scopeParams](modules/scopeParams.md)
789. [namedIteration](modules/namedIteration.md)
790. [namedIteration.test](modules/namedIteration.test.md)
791. [workScope](modules/workScope.md)
792. [useScopeLink](modules/useScopeLink.md)
793. [Breadcrumbs](modules/Breadcrumbs.md)
794. [RouteErrorBoundary](modules/RouteErrorBoundary.md)
795. [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md)
796. [PlanReturnBar](modules/PlanReturnBar.md)
797. [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md)
798. [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md)
799. [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md)
800. [SetupReturnBar](modules/SetupReturnBar.md)
801. [useScopeLink.test](modules/useScopeLink.test.md)
802. [workScope.test](modules/workScope.test.md)
803. [scopeParams.check.test](modules/scopeParams.check.test.md)
804. [workspaces](modules/workspaces.md)
805. [workspaces.test](modules/workspaces.test.md)
806. [LandingPage](modules/LandingPage.md)
807. [NotFoundPage](modules/NotFoundPage.md)
808. [healthService](modules/healthService.md)
809. [SystemHealthPanel](modules/SystemHealthPanel.md)
810. [iterationStore](modules/iterationStore.md)
811. [iterationStore.test](modules/iterationStore.test.md)
812. [themeStore](modules/themeStore.md)
813. [BareLayout](modules/BareLayout.md)
814. [colorRoles.test](modules/colorRoles.test.md)
815. [planning-masters.test](modules/planning-masters.test.md)
816. [accessibilityInvariants](modules/accessibilityInvariants.md)
817. [modelAwareRouting](modules/modelAwareRouting.md)
818. [taskDetail](modules/taskDetail.md)
819. [lintRules.test](modules/lintRules.test.md)
820. [pageChrome](modules/pageChrome.md)
821. [renderWithProviders](modules/renderWithProviders.md)
822. [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md)
823. [UnscheduledTasks.test](modules/UnscheduledTasks.test.md)
824. [BareLayout.test](modules/BareLayout.test.md)
825. [PlanReturnBar.test](modules/PlanReturnBar.test.md)
826. [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md)
827. [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md)
828. [FilterBar.test](modules/FilterBar.test.md)
829. [OverflowMenu.test](modules/OverflowMenu.test.md)
830. [PageLayout.test](modules/PageLayout.test.md)
831. [ViewSwitch.test](modules/ViewSwitch.test.md)
832. [LandingPage.test](modules/LandingPage.test.md)
833. [renderWithProviders.test](modules/renderWithProviders.test.md)
834. [routeRegistry](modules/routeRegistry.md)
835. [setup](modules/setup.md)
836. [types_agent](modules/types_agent.md)
837. [analyticsScope](modules/analyticsScope.md)
838. [types_calendar](modules/types_calendar.md)
839. [deliveryMetrics](modules/deliveryMetrics.md)
840. [emailSettings](modules/emailSettings.md)
841. [executionUsage](modules/executionUsage.md)
842. [types_gantt](modules/types_gantt.md)
843. [types_github](modules/types_github.md)
844. [types_iteration](modules/types_iteration.md)
845. [types_label](modules/types_label.md)
846. [outboundWebhook](modules/outboundWebhook.md)
847. [types_project](modules/types_project.md)
848. [types_release](modules/types_release.md)
849. [requestSource](modules/requestSource.md)
850. [savedView](modules/savedView.md)
851. [schedulingRules](modules/schedulingRules.md)
852. [EffortModifierCard](modules/EffortModifierCard.md)
853. [EffortModifierCard.test](modules/EffortModifierCard.test.md)
854. [SchedulingPassCard](modules/SchedulingPassCard.md)
855. [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md)
856. [systemSettings](modules/systemSettings.md)
857. [types_task](modules/types_task.md)
858. [types_team](modules/types_team.md)
859. [types_template](modules/types_template.md)
860. [types_triage](modules/types_triage.md)
861. [workMetrics](modules/workMetrics.md)
862. [agentAccess](modules/agentAccess.md)
863. [useAgentAccess](modules/useAgentAccess.md)
864. [apiError](modules/apiError.md)
865. [QueryState](modules/QueryState.md)
866. [taskEditorContract](modules/taskEditorContract.md)
867. [TaskBriefEditor](modules/TaskBriefEditor.md)
868. [TaskBriefEditor.test](modules/TaskBriefEditor.test.md)
869. [TriageDraftPreview](modules/TriageDraftPreview.md)
870. [MutationSuccessFeedback](modules/MutationSuccessFeedback.md)
871. [mutationFeedback.test](modules/mutationFeedback.test.md)
872. [adminAccess](modules/adminAccess.md)
873. [OperatorIdentityNotice](modules/OperatorIdentityNotice.md)
874. [useAdminAccess](modules/useAdminAccess.md)
875. [useAdminView](modules/useAdminView.md)
876. [AdminViewIndicator](modules/AdminViewIndicator.md)
877. [AdminViewIndicator.test](modules/AdminViewIndicator.test.md)
878. [useAdminView.test](modules/useAdminView.test.md)
879. [api](modules/api.md)
880. [identityService](modules/identityService.md)
881. [NativeConnectionPage](modules/NativeConnectionPage.md)
882. [NativeConnectionPage.test](modules/NativeConnectionPage.test.md)
883. [adminAccessService](modules/adminAccessService.md)
884. [AdminAccessPanel](modules/AdminAccessPanel.md)
885. [useAdminUnlock](modules/useAdminUnlock.md)
886. [AdminLockedSurface](modules/AdminLockedSurface.md)
887. [AdminLockedSurface.test](modules/AdminLockedSurface.test.md)
888. [AdminAccessGate](modules/AdminAccessGate.md)
889. [AdminAccessGate.test](modules/AdminAccessGate.test.md)
890. [agentService](modules/agentService.md)
891. [useAgentTeamReadiness](modules/useAgentTeamReadiness.md)
892. [useWaitingAgents](modules/useWaitingAgents.md)
893. [agentService.test](modules/agentService.test.md)
894. [deliveryMetricsService](modules/deliveryMetricsService.md)
895. [discussionService](modules/discussionService.md)
896. [emailSettingsService](modules/emailSettingsService.md)
897. [executionUsageService](modules/executionUsageService.md)
898. [ganttService](modules/ganttService.md)
899. [githubService](modules/githubService.md)
900. [labelService](modules/labelService.md)
901. [LabelSelector](modules/LabelSelector.md)
902. [outboundWebhookService](modules/outboundWebhookService.md)
903. [planShareService](modules/planShareService.md)
904. [planningInputService](modules/planningInputService.md)
905. [usePlanningObservation](modules/usePlanningObservation.md)
906. [PlanningInputBoundary](modules/PlanningInputBoundary.md)
907. [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md)
908. [calendarService](modules/calendarService.md)
909. [WorkCalendarSettings](modules/WorkCalendarSettings.md)
910. [InteractiveCalendar.test](modules/InteractiveCalendar.test.md)
911. [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md)
912. [PersonCapacity](modules/PersonCapacity.md)
913. [PersonCapacity.test](modules/PersonCapacity.test.md)
914. [exportService](modules/exportService.md)
915. [IterationImportDialog](modules/IterationImportDialog.md)
916. [iterationService](modules/iterationService.md)
917. [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md)
918. [planProgress.test](modules/planProgress.test.md)
919. [planningNavigationInvalidation](modules/planningNavigationInvalidation.md)
920. [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md)
921. [useWorkScope](modules/useWorkScope.md)
922. [useAnalyticsScope](modules/useAnalyticsScope.md)
923. [useWorkScope.test](modules/useWorkScope.test.md)
924. [workspaceQueryPolicy](modules/workspaceQueryPolicy.md)
925. [IdentityProvider](modules/IdentityProvider.md)
926. [AdminAccessPanel.test](modules/AdminAccessPanel.test.md)
927. [useLiveWindow.test](modules/useLiveWindow.test.md)
928. [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md)
929. [planningInputService.test](modules/planningInputService.test.md)
930. [projectService](modules/projectService.md)
931. [AddMilestoneModal](modules/AddMilestoneModal.md)
932. [SetDatesPopover](modules/SetDatesPopover.md)
933. [GitHubSettingsPanel](modules/GitHubSettingsPanel.md)
934. [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md)
935. [CreateProjectModal](modules/CreateProjectModal.md)
936. [FirstRunLanding](modules/FirstRunLanding.md)
937. [useFirstRunProgress](modules/useFirstRunProgress.md)
938. [useGetStarted](modules/useGetStarted.md)
939. [useNextSetupAction](modules/useNextSetupAction.md)
940. [NextStepEmptyState](modules/NextStepEmptyState.md)
941. [NextStepEmptyState.test](modules/NextStepEmptyState.test.md)
942. [releaseService](modules/releaseService.md)
943. [ReleaseArchiveForm](modules/ReleaseArchiveForm.md)
944. [ReleaseMoveForm](modules/ReleaseMoveForm.md)
945. [requestSourceService](modules/requestSourceService.md)
946. [savedViewService](modules/savedViewService.md)
947. [schedulingRulesService](modules/schedulingRulesService.md)
948. [sessionService](modules/sessionService.md)
949. [snapshotService](modules/snapshotService.md)
950. [snapshotVersions.test](modules/snapshotVersions.test.md)
951. [systemSettingsService](modules/systemSettingsService.md)
952. [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md)
953. [SystemLanguageProvider](modules/SystemLanguageProvider.md)
954. [taskService](modules/taskService.md)
955. [DeliveryDependencies](modules/DeliveryDependencies.md)
956. [DeliveryDependencies.test](modules/DeliveryDependencies.test.md)
957. [ImportTasksModal](modules/ImportTasksModal.md)
958. [MetricCount](modules/MetricCount.md)
959. [TaskContextSummary](modules/TaskContextSummary.md)
960. [TaskDependencySelector](modules/TaskDependencySelector.md)
961. [TaskMergeDialog](modules/TaskMergeDialog.md)
962. [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md)
963. [TaskPostponeForm](modules/TaskPostponeForm.md)
964. [TaskRecordProvenance](modules/TaskRecordProvenance.md)
965. [TaskTextEditorModal](modules/TaskTextEditorModal.md)
966. [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md)
967. [taskEditorSnapshot](modules/taskEditorSnapshot.md)
968. [useAgentRowFacts](modules/useAgentRowFacts.md)
969. [useTaskReviewer](modules/useTaskReviewer.md)
970. [TaskReviewer](modules/TaskReviewer.md)
971. [TriageActionModal](modules/TriageActionModal.md)
972. [overviewBacklog](modules/overviewBacklog.md)
973. [taskDependencyVersions.test](modules/taskDependencyVersions.test.md)
974. [teamService](modules/teamService.md)
975. [TeamForm](modules/TeamForm.md)
976. [TeamForm.test](modules/TeamForm.test.md)
977. [capacityMutations](modules/capacityMutations.md)
978. [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md)
979. [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md)
980. [GanttBarInputs](modules/GanttBarInputs.md)
981. [AssigneePicker](modules/AssigneePicker.md)
982. [useTaskRowEdits](modules/useTaskRowEdits.md)
983. [useIterationRowData](modules/useIterationRowData.md)
984. [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md)
985. [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md)
986. [ImportTeamModal](modules/ImportTeamModal.md)
987. [ImportTeamModal.test](modules/ImportTeamModal.test.md)
988. [VacationCsvImport](modules/VacationCsvImport.md)
989. [sampleProject](modules/sampleProject.md)
990. [SampleProjectAction](modules/SampleProjectAction.md)
991. [LocalProfilePicker](modules/LocalProfilePicker.md)
992. [GetStartedPanel](modules/GetStartedPanel.md)
993. [AccountMenu](modules/AccountMenu.md)
994. [UserSessionBadge](modules/UserSessionBadge.md)
995. [UserSessionBadge.test](modules/UserSessionBadge.test.md)
996. [IdentityProvider.test](modules/IdentityProvider.test.md)
997. [assignmentOptions](modules/assignmentOptions.md)
998. [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md)
999. [templateService](modules/templateService.md)
1000. [TemplateLabelSettings](modules/TemplateLabelSettings.md)
1001. [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md)
1002. [timeEntryService](modules/timeEntryService.md)
1003. [useTimeEntries](modules/useTimeEntries.md)
1004. [timeEntryService.test](modules/timeEntryService.test.md)
1005. [triageService](modules/triageService.md)
1006. [AppSidebar](modules/AppSidebar.md)
1007. [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md)
1008. [AppSidebar.test](modules/AppSidebar.test.md)
1009. [QuickCapture](modules/QuickCapture.md)
1010. [QuickCapture.test](modules/QuickCapture.test.md)
1011. [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md)
1012. [usePlanningReadiness](modules/usePlanningReadiness.md)
1013. [usePlanningReadiness.test](modules/usePlanningReadiness.test.md)
1014. [planningScope.test](modules/planningScope.test.md)
1015. [workspaceApi](modules/workspaceApi.md)
1016. [pageChrome.test](modules/pageChrome.test.md)
1017. [apiError.routing.test](modules/apiError.routing.test.md)
1018. [copyText](modules/copyText.md)
1019. [CopyableBlock](modules/CopyableBlock.md)
1020. [copyText.test](modules/copyText.test.md)
1021. [focusLifecycle](modules/focusLifecycle.md)
1022. [focusLifecycle.test](modules/focusLifecycle.test.md)
1023. [formatDate](modules/formatDate.md)
1024. [DeliveryAnalytics](modules/DeliveryAnalytics.md)
1025. [ExecutionUsagePanel](modules/ExecutionUsagePanel.md)
1026. [VacationManager](modules/VacationManager.md)
1027. [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md)
1028. [IterationForm](modules/IterationForm.md)
1029. [IterationEditorDrawer](modules/IterationEditorDrawer.md)
1030. [IterationForm.test](modules/IterationForm.test.md)
1031. [ScopeBar](modules/ScopeBar.md)
1032. [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md)
1033. [ScopeBar.test](modules/ScopeBar.test.md)
1034. [NotificationsPanel](modules/NotificationsPanel.md)
1035. [CapacityIssueList](modules/CapacityIssueList.md)
1036. [CapacityIssueList.test](modules/CapacityIssueList.test.md)
1037. [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md)
1038. [PlanShareSection](modules/PlanShareSection.md)
1039. [PlanReviewSection](modules/PlanReviewSection.md)
1040. [PlanShareSection.test](modules/PlanShareSection.test.md)
1041. [ProjectIterationsSection](modules/ProjectIterationsSection.md)
1042. [ReleaseDeploymentHistory](modules/ReleaseDeploymentHistory.md)
1043. [ConnectedReadersPanel](modules/ConnectedReadersPanel.md)
1044. [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md)
1045. [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md)
1046. [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md)
1047. [TaskDiscussion](modules/TaskDiscussion.md)
1048. [TaskDiscussion.test](modules/TaskDiscussion.test.md)
1049. [TaskPostponementPanel](modules/TaskPostponementPanel.md)
1050. [TaskReviewHistory](modules/TaskReviewHistory.md)
1051. [TaskReviewHistory.test](modules/TaskReviewHistory.test.md)
1052. [TimeEntriesPanel](modules/TimeEntriesPanel.md)
1053. [TimeEntriesReport](modules/TimeEntriesReport.md)
1054. [TimeEntriesReport.test](modules/TimeEntriesReport.test.md)
1055. [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md)
1056. [ModelCatalog](modules/ModelCatalog.md)
1057. [ModelBindings](modules/ModelBindings.md)
1058. [RuntimeIdentity](modules/RuntimeIdentity.md)
1059. [AgentManifestWorkflow](modules/AgentManifestWorkflow.md)
1060. [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md)
1061. [ConnectionSteps](modules/ConnectionSteps.md)
1062. [ConnectionSteps.test](modules/ConnectionSteps.test.md)
1063. [TeamProfileManager](modules/TeamProfileManager.md)
1064. [TeamDirectory](modules/TeamDirectory.md)
1065. [TeamProfileManager.test](modules/TeamProfileManager.test.md)
1066. [TriageRow](modules/TriageRow.md)
1067. [TriageList](modules/TriageList.md)
1068. [TriageList.test](modules/TriageList.test.md)
1069. [TriageSuggestions](modules/TriageSuggestions.md)
1070. [planEvidence](modules/planEvidence.md)
1071. [PlanSharePage](modules/PlanSharePage.md)
1072. [PlanSharePage.test](modules/PlanSharePage.test.md)
1073. [scopedPageRender.test](modules/scopedPageRender.test.md)
1074. [graphLimitError](modules/graphLimitError.md)
1075. [modelRouting](modules/modelRouting.md)
1076. [RoutingCandidateComparison](modules/RoutingCandidateComparison.md)
1077. [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md)
1078. [ConnectAgentSteps](modules/ConnectAgentSteps.md)
1079. [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md)
1080. [modelRouting.test](modules/modelRouting.test.md)
1081. [protectedQueries](modules/protectedQueries.md)
1082. [AssignedAgentsSummary](modules/AssignedAgentsSummary.md)
1083. [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md)
1084. [TaskRoutingPanel](modules/TaskRoutingPanel.md)
1085. [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md)
1086. [AgentAccessPanel](modules/AgentAccessPanel.md)
1087. [AgentAccessPanel.test](modules/AgentAccessPanel.test.md)
1088. [EmailSettingsPanel](modules/EmailSettingsPanel.md)
1089. [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md)
1090. [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md)
1091. [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md)
1092. [QualificationKeysPanel](modules/QualificationKeysPanel.md)
1093. [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md)
1094. [RuntimeConfigSettings](modules/RuntimeConfigSettings.md)
1095. [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md)
1096. [SchedulingRulesSettings](modules/SchedulingRulesSettings.md)
1097. [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md)
1098. [PipelineTaskEvidence](modules/PipelineTaskEvidence.md)
1099. [usePipeline](modules/usePipeline.md)
1100. [AgentModelAdministration](modules/AgentModelAdministration.md)
1101. [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md)
1102. [TeamPage](modules/TeamPage.md)
1103. [AgentModelAdministration.test](modules/AgentModelAdministration.test.md)
1104. [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md)
1105. [TeamPage.test](modules/TeamPage.test.md)
1106. [TeamPage.transport.test](modules/TeamPage.transport.test.md)
1107. [routingCheck](modules/routingCheck.md)
1108. [RoutingCheckNotice](modules/RoutingCheckNotice.md)
1109. [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md)
1110. [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md)
1111. [TaskBulkReassign.test](modules/TaskBulkReassign.test.md)
1112. [TaskReassign](modules/TaskReassign.md)
1113. [TaskRoutingSummary](modules/TaskRoutingSummary.md)
1114. [TaskSelectionBar](modules/TaskSelectionBar.md)
1115. [safeUrl](modules/safeUrl.md)
1116. [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md)
1117. [ProjectRequestsTab](modules/ProjectRequestsTab.md)
1118. [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md)
1119. [TaskEvidenceHistory](modules/TaskEvidenceHistory.md)
1120. [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md)
1121. [TaskTimelinePanel](modules/TaskTimelinePanel.md)
1122. [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md)
1123. [TriageDetailPanel](modules/TriageDetailPanel.md)
1124. [TriageConvertSource](modules/TriageConvertSource.md)
1125. [ConvertTriageDrawer](modules/ConvertTriageDrawer.md)
1126. [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md)
1127. [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md)
1128. [ContextHelp](modules/ContextHelp.md)
1129. [AppTopNav](modules/AppTopNav.md)
1130. [AppTopNav.test](modules/AppTopNav.test.md)
1131. [ContextHelp.test](modules/ContextHelp.test.md)
1132. [shellViewport.test](modules/shellViewport.test.md)
1133. [AccountMenu.test](modules/AccountMenu.test.md)
1134. [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md)
1135. [SettingsPage](modules/SettingsPage.md)
1136. [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md)
1137. [SettingsPage.labels.test](modules/SettingsPage.labels.test.md)
1138. [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md)
1139. [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md)
1140. [taskFilterDefaults](modules/taskFilterDefaults.md)
1141. [TaskFiltersBar](modules/TaskFiltersBar.md)
1142. [TaskFiltersBar.test](modules/TaskFiltersBar.test.md)
1143. [taskViewParams](modules/taskViewParams.md)
1144. [taskViewParams.test](modules/taskViewParams.test.md)
1145. [taskViewState](modules/taskViewState.md)
1146. [savedViewState](modules/savedViewState.md)
1147. [useSavedViewManager](modules/useSavedViewManager.md)
1148. [savedViewState.test](modules/savedViewState.test.md)
1149. [taskFilters](modules/taskFilters.md)
1150. [taskFilters.test](modules/taskFilters.test.md)
1151. [taskState](modules/taskState.md)
1152. [ReleaseForm](modules/ReleaseForm.md)
1153. [KanbanStoppedLane](modules/KanbanStoppedLane.md)
1154. [PagedTaskBrowser](modules/PagedTaskBrowser.md)
1155. [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md)
1156. [StatusChangeControl](modules/StatusChangeControl.md)
1157. [TaskSupersedeForm](modules/TaskSupersedeForm.md)
1158. [TaskWorkPanel](modules/TaskWorkPanel.md)
1159. [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md)
1160. [TaskPostponement.test](modules/TaskPostponement.test.md)
1161. [TaskReadView](modules/TaskReadView.md)
1162. [TaskReadView.brief.test](modules/TaskReadView.brief.test.md)
1163. [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md)
1164. [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md)
1165. [TaskReadView.operatorKey.test](modules/TaskReadView.operatorKey.test.md)
1166. [TaskReadView.test](modules/TaskReadView.test.md)
1167. [TaskReassign.test](modules/TaskReassign.test.md)
1168. [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md)
1169. [TaskWorkPanel.test](modules/TaskWorkPanel.test.md)
1170. [taskSearchResults](modules/taskSearchResults.md)
1171. [CommandMenu](modules/CommandMenu.md)
1172. [AppShell](modules/AppShell.md)
1173. [App](modules/App.md)
1174. [App.legacyRoutes.test](modules/App.legacyRoutes.test.md)
1175. [AppShell.test](modules/AppShell.test.md)
1176. [CommandMenu.test](modules/CommandMenu.test.md)
1177. [taskStateChip](modules/taskStateChip.md)
1178. [PlanAgentDefinitionSection](modules/PlanAgentDefinitionSection.md)
1179. [DefinitionReasonsChip](modules/DefinitionReasonsChip.md)
1180. [taskRowParts](modules/taskRowParts.md)
1181. [DefinitionReasonsChip.test](modules/DefinitionReasonsChip.test.md)
1182. [KanbanCard](modules/KanbanCard.md)
1183. [KanbanColumn](modules/KanbanColumn.md)
1184. [KanbanColumn.test](modules/KanbanColumn.test.md)
1185. [TaskRow](modules/TaskRow.md)
1186. [StoppedWork.test](modules/StoppedWork.test.md)
1187. [TaskRow.test](modules/TaskRow.test.md)
1188. [src_main](modules/src_main.md)
1189. [SettingsPage.test](modules/SettingsPage.test.md)
1190. [accessibilityInvariants.test](modules/accessibilityInvariants.test.md)
1191. [teamMemberLabels](modules/teamMemberLabels.md)
1192. [InitiativeForm](modules/InitiativeForm.md)
1193. [InitiativeGroupHeader](modules/InitiativeGroupHeader.md)
1194. [RoadmapView](modules/RoadmapView.md)
1195. [RoadmapView.test](modules/RoadmapView.test.md)
1196. [sampleProject.test](modules/sampleProject.test.md)
1197. [templateDefaults](modules/templateDefaults.md)
1198. [ProjectForm](modules/ProjectForm.md)
1199. [ProjectForm.test](modules/ProjectForm.test.md)
1200. [TaskForm](modules/TaskForm.md)
1201. [AssigneePicker.test](modules/AssigneePicker.test.md)
1202. [GuardedTaskDrawer](modules/GuardedTaskDrawer.md)
1203. [BacklogPanel](modules/BacklogPanel.md)
1204. [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md)
1205. [TaskEditorDrawer](modules/TaskEditorDrawer.md)
1206. [TaskEditDrawer](modules/TaskEditDrawer.md)
1207. [GanttChart](modules/GanttChart.md)
1208. [GanttChart.test](modules/GanttChart.test.md)
1209. [TaskEditDrawer.test](modules/TaskEditDrawer.test.md)
1210. [ProjectTaskTree](modules/ProjectTaskTree.md)
1211. [ProjectTasksTab](modules/ProjectTasksTab.md)
1212. [ProjectTaskTree.test](modules/ProjectTaskTree.test.md)
1213. [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md)
1214. [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md)
1215. [TaskForm.focusField.test](modules/TaskForm.focusField.test.md)
1216. [TaskForm.test](modules/TaskForm.test.md)
1217. [TaskFormSections.test](modules/TaskFormSections.test.md)
1218. [CreateTriageDrawer](modules/CreateTriageDrawer.md)
1219. [GanttPage](modules/GanttPage.md)
1220. [GanttPage.test](modules/GanttPage.test.md)
1221. [MyWorkPage](modules/MyWorkPage.md)
1222. [MyWorkPage.test](modules/MyWorkPage.test.md)
1223. [TriagePage](modules/TriagePage.md)
1224. [TriagePage.test](modules/TriagePage.test.md)
1225. [ganttChrome.test](modules/ganttChrome.test.md)
1226. [visibleWork](modules/visibleWork.md)
1227. [KanbanBoard](modules/KanbanBoard.md)
1228. [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md)
1229. [KanbanBoard.test](modules/KanbanBoard.test.md)
1230. [TaskList](modules/TaskList.md)
1231. [TaskList.test](modules/TaskList.test.md)
1232. [overviewSignals](modules/overviewSignals.md)
1233. [PipelineView](modules/PipelineView.md)
1234. [assigneeDisplay.test](modules/assigneeDisplay.test.md)
1235. [overviewSignals.test](modules/overviewSignals.test.md)
1236. [TasksPage](modules/TasksPage.md)
1237. [backlogScope.test](modules/backlogScope.test.md)
1238. [TasksPage.board.test](modules/TasksPage.board.test.md)
1239. [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md)
1240. [TasksPage.test](modules/TasksPage.test.md)
1241. [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md)
1242. [visibleWork.test](modules/visibleWork.test.md)
1243. [workNumbers](modules/workNumbers.md)
1244. [OnTrackSummary](modules/OnTrackSummary.md)
1245. [StatusDistribution](modules/StatusDistribution.md)
1246. [IterationOutlook.test](modules/IterationOutlook.test.md)
1247. [CapacityTable](modules/CapacityTable.md)
1248. [TeamList](modules/TeamList.md)
1249. [CapacitySection](modules/CapacitySection.md)
1250. [CapacitySection.test](modules/CapacitySection.test.md)
1251. [IterationCapacityLine](modules/IterationCapacityLine.md)
1252. [TeamList.test](modules/TeamList.test.md)
1253. [IterationList](modules/IterationList.md)
1254. [AllIterationsDrawer](modules/AllIterationsDrawer.md)
1255. [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md)
1256. [PlanBlockersSection](modules/PlanBlockersSection.md)
1257. [PlanIterationDrawers](modules/PlanIterationDrawers.md)
1258. [PlanScheduleSection](modules/PlanScheduleSection.md)
1259. [PlanWorkSection](modules/PlanWorkSection.md)
1260. [projectDetailShared](modules/projectDetailShared.md)
1261. [MilestoneFormDrawer](modules/MilestoneFormDrawer.md)
1262. [MilestonesSection](modules/MilestonesSection.md)
1263. [PostUpdateDrawer](modules/PostUpdateDrawer.md)
1264. [ProjectHeaderFields](modules/ProjectHeaderFields.md)
1265. [ProjectReleasesTab](modules/ProjectReleasesTab.md)
1266. [ProjectReleasesTab.test](modules/ProjectReleasesTab.test.md)
1267. [ProjectSummaryTab](modules/ProjectSummaryTab.md)
1268. [ProjectUpdatesTab](modules/ProjectUpdatesTab.md)
1269. [WorkMetricsLine](modules/WorkMetricsLine.md)
1270. [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md)
1271. [MetricCount.test](modules/MetricCount.test.md)
1272. [planningLinks.test](modules/planningLinks.test.md)
1273. [AnalyticsPage](modules/AnalyticsPage.md)
1274. [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md)
1275. [scopedPages.test](modules/scopedPages.test.md)
1276. [AnalyticsPage.test](modules/AnalyticsPage.test.md)
1277. [OverviewPage](modules/OverviewPage.md)
1278. [GetStartedPanel.test](modules/GetStartedPanel.test.md)
1279. [OverviewPage.test](modules/OverviewPage.test.md)
1280. [PlanPage](modules/PlanPage.md)
1281. [planProgressPlacement.test](modules/planProgressPlacement.test.md)
1282. [GetStartedFlow.test](modules/GetStartedFlow.test.md)
1283. [PlanIterations.test](modules/PlanIterations.test.md)
1284. [PlanPage.test](modules/PlanPage.test.md)
1285. [ProjectDetailPage](modules/ProjectDetailPage.md)
1286. [ProjectDetailPage.test](modules/ProjectDetailPage.test.md)
1287. [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md)
1288. [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md)
1289. [ProjectsPage](modules/ProjectsPage.md)
1290. [ProjectsPage.test](modules/ProjectsPage.test.md)
1291. [destinationEmptyStates.test](modules/destinationEmptyStates.test.md)
1292. [vite.config](modules/vite.config.md)
1293. [vitest.config](modules/vitest.config.md)
1294. [create_agent_actor](modules/create_agent_actor.md)
1295. [generate_workchord_keys](modules/generate_workchord_keys.md)
1296. [setup_agent_team](modules/setup_agent_team.md)
1297. [build_agent_skills](modules/build_agent_skills.md)
1298. [build_frontend_image_identity](modules/build_frontend_image_identity.md)
1299. [android_qualification](modules/android_qualification.md)
1300. [android_web_peer](modules/android_web_peer.md)
1301. [apt_runtime](modules/apt_runtime.md)
1302. [browser_performance](modules/browser_performance.md)
1303. [browser_planning_inputs](modules/browser_planning_inputs.md)
1304. [browser_worker](modules/browser_worker.md)
1305. [browser_managed_work](modules/browser_managed_work.md)
1306. [browser_write_readback](modules/browser_write_readback.md)
1307. [check_markdown_links](modules/check_markdown_links.md)
1308. [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md)
1309. [check_postgresql_documentation](modules/check_postgresql_documentation.md)
1310. [ci_runtime](modules/ci_runtime.md)
1311. [classify_change_scope](modules/classify_change_scope.md)
1312. [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md)
1313. [postgres_runtime](modules/postgres_runtime.md)
1314. [qualify_iteration_job](modules/qualify_iteration_job.md)
1315. [run_android_checks](modules/run_android_checks.md)
1316. [run_disposable_checks](modules/run_disposable_checks.md)
1317. [select_backend_tests](modules/select_backend_tests.md)
1318. [serve_disposable_api](modules/serve_disposable_api.md)
1319. [serve_disposable_oidc](modules/serve_disposable_oidc.md)
1320. [test_apt_runtime](modules/test_apt_runtime.md)
1321. [test_check_markdown_links](modules/test_check_markdown_links.md)
1322. [test_ci_runtime](modules/test_ci_runtime.md)
1323. [test_classify_change_scope](modules/test_classify_change_scope.md)
1324. [test_database_shards](modules/test_database_shards.md)
1325. [test_native_runtimes](modules/test_native_runtimes.md)
1326. [test_select_backend_tests](modules/test_select_backend_tests.md)
1327. [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md)
1328. [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md)
1329. [generate_agent_team_contract](modules/generate_agent_team_contract.md)
1330. [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md)
1331. [generate_client_contract](modules/generate_client_contract.md)
1332. [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md)
1333. [load_common](modules/load_common.md)
1334. [collect](modules/collect.md)
1335. [result](modules/result.md)
1336. [compare](modules/compare.md)
1337. [finalize](modules/finalize.md)
1338. [qualify](modules/qualify.md)
1339. [resilience](modules/resilience.md)
1340. [run](modules/run.md)
1341. [seal](modules/seal.md)
1342. [seed](modules/seed.md)
1343. [source_binding](modules/source_binding.md)
1344. [local_baseline](modules/local_baseline.md)
1345. [service_worksets](modules/service_worksets.md)
1346. [export_acceptance_artifacts](modules/export_acceptance_artifacts.md)
1347. [isolated_rehearsal](modules/isolated_rehearsal.md)
1348. [record_release_deployment](modules/record_release_deployment.md)
1349. [seed_adoption_env](modules/seed_adoption_env.md)
1350. [write_deployment_record](modules/write_deployment_record.md)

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
| [schemas_model_card](modules/schemas_model_card.md) | `_NOT_NULL_ON_UPDATE = frozenset` |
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
| [test_model_cards_migration](modules/test_model_cards_migration.md) | `_CARD = text` |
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
