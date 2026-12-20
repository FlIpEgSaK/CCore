/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_pair_eligibility.c                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/23 15:43:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/23 15:43:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <string.h>

static void	init_case(t_sim *sim, t_coder *coders, t_dongle *dongles,
		t_req *requests)
{
	int	index;

	memset(sim, 0, sizeof(*sim));
	memset(coders, 0, sizeof(t_coder) * 3);
	memset(dongles, 0, sizeof(t_dongle) * 3);
	sim->coder_count = 3;
	sim->coders = coders;
	sim->dongles = dongles;
	index = 0;
	while (index < 3)
	{
		coders[index].id = index;
		coders[index].left_id = index;
		coders[index].right_id = (index + 1) % 3;
		index++;
	}
	dongles[0].wait_queue.items = requests;
	dongles[0].wait_queue.capacity = 2;
	requests[0] = (t_req){2, 10, 0};
	requests[1] = (t_req){0, 20, 1};
}

static int	check_blocked_head_is_bypassed(t_sched_type policy)
{
	t_sim		sim;
	t_coder		coders[3];
	t_dongle	dongles[3];
	t_req		requests[2];

	init_case(&sim, coders, dongles, requests);
	sim.scheduler = policy;
	if (!heap_push(&dongles[0].wait_queue, requests[0], policy)
		|| !heap_push(&dongles[0].wait_queue, requests[1], policy))
		return (0);
	dongles[2].is_taken = true;
	return (pair_is_eligible_head(&sim, 0, 0, 0));
}

static int	check_runnable_head_is_not_bypassed(t_sched_type policy)
{
	t_sim		sim;
	t_coder		coders[3];
	t_dongle	dongles[3];
	t_req		requests[2];

	init_case(&sim, coders, dongles, requests);
	sim.scheduler = policy;
	if (!heap_push(&dongles[0].wait_queue, requests[0], policy)
		|| !heap_push(&dongles[0].wait_queue, requests[1], policy))
		return (0);
	return (!pair_is_eligible_head(&sim, 0, 0, 0)
		&& pair_is_eligible_head(&sim, 0, 2, 0));
}

static int	check_own_dongles_rules(t_sched_type policy)
{
	t_sim		sim;
	t_coder		coders[3];
	t_dongle	dongles[3];
	t_req		requests[2];

	init_case(&sim, coders, dongles, requests);
	sim.scheduler = policy;
	if (!heap_push(&dongles[0].wait_queue, requests[0], policy)
		|| !heap_push(&dongles[0].wait_queue, requests[1], policy))
		return (0);
	heap_pop(&dongles[0].wait_queue, policy);
	if (!pair_is_eligible_head(&sim, 0, 0, 0))
		return (0);
	dongles[1].is_taken = true;
	if (pair_is_eligible_head(&sim, 0, 0, 0))
		return (0);
	dongles[1].is_taken = false;
	dongles[0].available_at_ms = 100;
	return (!pair_is_eligible_head(&sim, 0, 0, 99)
		&& pair_is_eligible_head(&sim, 0, 0, 100));
}

int	main(void)
{
	if (!check_blocked_head_is_bypassed(SCHED_POLICY_FIFO)
		|| !check_blocked_head_is_bypassed(SCHED_POLICY_EDF))
		return (1);
	if (!check_runnable_head_is_not_bypassed(SCHED_POLICY_FIFO)
		|| !check_runnable_head_is_not_bypassed(SCHED_POLICY_EDF))
		return (2);
	if (!check_own_dongles_rules(SCHED_POLICY_FIFO)
		|| !check_own_dongles_rules(SCHED_POLICY_EDF))
		return (3);
	return (0);
}
