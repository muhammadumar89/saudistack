---
title: Keep five million riders a week on time: Saudi sovereign AI for metro fleets
seo_title: AI for Metro Fleet Reliability in Saudi Arabia
subtitle: Riyadh's public transport passed half a billion riders in two years. An AI the operator owns reads every train's signals and work orders together, so a weak part is found before it stops a train at the peak.
date: 2026-12-10
institution: Urban rail and public transport
problem: Train condition signals, work orders and the timetable sit in separate systems, so a part that is wearing out is often found only when it fails in service
source_url: https://english.ajel.sa/saudi-arabia/fxv2vpgu0
corroboration_url: https://sabq.org/article/6jc6uo2
architecture_url: https://codeatoms.ai/passenger-rail-fleet-saudi-arabia/
ontology_url: /ontology/rail-and-aviation/
cover_photo: /assets/blog/metro-fleet-reliability-saudi-arabia.jpg
cover_alt: The woven ceiling of a Riyadh Metro station
cover_credit: Photo: MDAMIRUMAR, Riyadh · Pexels
description: Riyadh public transport carries over five million riders a week. An operator that owns its AI finds the weak part before it stops a train.
---
On 1 December 2026, the Royal Commission for Riyadh City announced that the capital's public transport network had passed 500 million passengers since it began.
The network now carries more than five million riders every week.

At that scale, one train that fails at the peak delays thousands of people.
Finding the weak part first is a decision worth owning.

## The problem

[Ajel](https://english.ajel.sa/saudi-arabia/fxv2vpgu0) reported the figures on 1 December: more than 331 million passengers on Riyadh Metro, 189 million on the bus network and 1.15 million on the on demand service.
The milestone came two years after the metro opened, with all six lines now running.

[Sabq](https://sabq.org/article/6jc6uo2) carried the same figures the same day, with weekly ridership above five million and operational punctuality above 99 percent.
That record is the asset to protect as ridership keeps growing.

## How it runs today

A metro fleet produces a constant stream of condition data.
Doors, brakes, traction and air conditioning each report on every trip.

The maintenance team works from work orders, the control centre works from the timetable, and the condition data sits in its own system.
Each is read well on its own, and rarely side by side.

So a part that is slowly wearing out can look normal in every single view.
It is found when it fails, and a failure at the peak is the most expensive kind.

## What the AI does

It keeps one model of the fleet.
Every train, every car, every part, every work order and every trip is a linked object in it.

It reads the condition signals with the repair history and the timetable together.
A door that has needed three adjustments in a month and now closes a little slower is flagged before it holds a train at a platform.

It proposes when to pull a train for work, in the hours the timetable can spare it.
Every flag shows the signals and the history behind it, so an engineer can check it in a minute.

## How it is deployed

The system runs inside the operator, on compute in the Kingdom.
It reads the train data through a one way link, so nothing can write back to a moving train.

Agents draft and people decide, by name.
A named fleet controller approves every decision to pull a train from service.

Every decision is recorded with the role, the time and the reason.
So each repair teaches the system something the next shift inherits.

## Why this is Saudi sovereign AI

The models are open weight models hosted in the Kingdom, on compute the operator or the Kingdom owns.
The fleet records stay under Saudi law, and what the system learns from every repair stays with the operator.

That is what [Saudi sovereign AI](/saudi-sovereign-ai/) means on a depot floor: the operator holds the model, the data, the meaning, the decision and the learning.
Trains run for decades; a better model goes in underneath, and nothing the operator has learned is lost.

The terms an institution should expect are set out in [what a Saudi institution owns](/what-the-institution-owns/).

## The reference design

The open design for this problem is [Passenger Rail Fleet for Saudi Arabia](https://codeatoms.ai/passenger-rail-fleet-saudi-arabia/), published by CodeNinja Atoms.
It was drawn for national passenger rail; the same fleet ontology, condition reading and named approvals serve a city metro.

The object model it draws on is the [Saudi Stack ontology for Rail and Aviation](/ontology/rail-and-aviation/).

This piece is written from public news reports and that open design.

## The goal

This is one problem in one network.
Saudi Stack exists to help Saudi Sovereign AI win, in the Kingdom and around the world.

Every operator, plant and institution that holds its own AI adds to that.
The depot is where it starts for transport.
